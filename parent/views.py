import asyncio
import json
import threading
import time
import uuid

import boto3
import requests
from allauth.socialaccount.adapter import get_adapter
from allauth.utils import get_request_param
from asgiref.sync import sync_to_async, async_to_sync
from botocore.exceptions import ClientError
from django.db import transaction
from django.http import HttpResponse, HttpResponseNotFound
from django.shortcuts import render, redirect
from django.template import TemplateDoesNotExist
from django.forms import ModelForm

from etsy_uploader.models import PaidStorageFile, EtsyToken, EtsyPreviewImage
from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda
from parent.forms import CreditsPackCodeForm
from parent.models import UUID, UserProfile, UploadedImage, CreditsPack, UsageCost, TimeTaken, Redirection
from django.conf import settings

from parent.utility_functions import is_verified, print_memory_allocation, get_filename_from_url, \
    get_file_size_from_url, set_session_item


async def redirection(request, name):
    print(f'redirection, name: {name}')
    try:
        rdr = await Redirection.objects.aget(name=name)
        url = rdr.url
        return redirect(url)
    except Redirection.DoesNotExist:
        return redirect('home')


def csrf_failure(request, reason=""):
    print(f'csrf_failure')
    return render(request, '403_csrf.html')


async def reset_password(request):
    return await specific_page(request, 'generic', 'account>password_reset')


async def login(request):
    return await specific_page(request, 'generic', 'account>login')


async def signup(request):
    return await specific_page(request, 'generic', 'account>signup')


async def user_profile(request):
    return await specific_page(request, 'generic', 'user_profile')


async def privacy_policy(request):
    return await specific_page(request, 'generic', 'privacy-policy')


async def terms_of_use(request):
    return await specific_page(request, 'generic', 'general-terms-conditions')


async def how_to_make_money(request):
    return await specific_page(request, 'generic', 'how-can-we-earn-money-online-from-home')


async def home(request):
    return render(request, 'base.html',
                  {
                      'is_authenticated': await is_authenticated(request),
                      'is_admin': await is_admin(request),
                  })


async def specific_page(request, template_folder, template_name):
    template_folder = template_folder.replace('-', '_')
    template_name = template_name.replace('-', '_')

    return render(request, 'base.html',
                  {'is_authenticated': await is_authenticated(request),
                   'is_admin': await is_admin(request),
                   'template_folder': template_folder,
                   'template_name': template_name})


async def specific_app(request, app_name):
    app_name = app_name.replace('-', '_')
    return render(request, 'base.html',
                  {'is_authenticated': await is_authenticated(request),
                   'is_admin': await is_admin(request),
                   'template_folder': app_name,
                   'template_name': app_name})


async def reload(request):
    return render(request, 'reload.html')


async def reload_profile(request):
    return render(request, 'reload_profile.html')


async def robots_txt_view(request):
    lines = [
        "User-Agent: *",
        "Disallow: /private/",
        # f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}"
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


async def favicon_view(request):
    return render(request, 'favicon.html')


async def get_presigned_url_for_upload(request):
    if request.method == 'POST':
        import json
        post_data = json.loads(request.body.decode("utf-8"))
        persistent = post_data.get('persistent', False)

        print('upload post_data', post_data)

        client = settings.S3_CLIENT

        s3_bucket = settings.AWS_STORAGE_TEMP_BUCKET_NAME

        filename = uuid.uuid4()
        object_name = f"uploaded_images/{filename}"
        if persistent:
            s3_bucket = settings.AWS_STORAGE_BUCKET_NAME
            object_name = f"media/{filename}"
            client = settings.S3_CLIENT

        if persistent == 'static':
            s3_bucket = 'fifdee-static'

        fields = {"acl": "public-read"}
        conditions = [
            {"acl": "public-read"},
            {"bucket": s3_bucket}
        ]

        try:
            response = client.generate_presigned_post(s3_bucket,
                                                      object_name,
                                                      Fields=fields,
                                                      Conditions=conditions,
                                                      ExpiresIn=172800)  # URL expiration time in seconds # 2 days

            if persistent == 'static':
                download_url = f"https://{s3_bucket}.s3.amazonaws.com/{object_name}"
            else:
                download_url = await sync_to_async(generate_private_s3_url)(filename, persistent=persistent)

            import json
            response['download_url'] = download_url

            print(response)

            return HttpResponse(json.dumps(response))

        except ClientError as e:
            print(e)
            return HttpResponse(e)

    return HttpResponse('get_presigned_url_for_upload should be a POST request')


@sync_to_async
def is_authenticated(request):
    if request.user.is_authenticated:
        return True
    else:
        return False


@sync_to_async
def is_admin(request):
    if request.user.is_superuser:
        return True
    else:
        return False


@sync_to_async
def is_admin_user(user):
    if user.is_superuser:
        return True
    else:
        return False


@sync_to_async
def change_credits_of_uuid(uuid, value):
    with transaction.atomic():
        uuid_model = UUID.objects.select_for_update().get(unique_id=uuid)
        uuid_model.credits -= value
        uuid_model.save()


@sync_to_async
def lower_credits_of_user(user, value):
    with transaction.atomic():
        user_profile = UserProfile.objects.select_for_update().get(user=user)
        user_profile.credits -= value
        user_profile.save()


@sync_to_async
def get_current_credits_of_user(user):
    try:
        userprofile = UserProfile.objects.get(user=user)
        return userprofile.credits
        # return user.userprofile.credits
    except Exception as e:
        print(e)
        return 0


@sync_to_async
def get_user_email(user):
    try:
        return user.email
    except Exception as e:
        print(e)
        return ''


@sync_to_async
def get_user_id(user):
    try:
        return user.id
    except Exception as e:
        print(e)
        return ''


@sync_to_async
def get_user_profile(user):
    try:
        return user.userprofile
    except Exception as e:
        print(e)
        return ''


@sync_to_async
def generate_private_s3_url_bucket_key(bucket, key):
    # Generate a private URL for the S3 object with a pre-signed URL
    return settings.S3_CLIENT.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=172800  # URL expiration time in seconds
    )


def generate_private_s3_url(filename, persistent=True):
    if persistent:
        s3_bucket = settings.AWS_STORAGE_BUCKET_NAME
        key = f"media/{filename}"
    else:
        s3_bucket = settings.AWS_STORAGE_TEMP_BUCKET_NAME
        key = f"uploaded_images/{filename}"

    return settings.S3_CLIENT.generate_presigned_url(
        "get_object",
        Params={"Bucket": s3_bucket, "Key": key, "ResponseContentDisposition": f'attachment; filename={filename}'},
        ExpiresIn=172800  # URL expiration time in seconds # 2 days
    )


@sync_to_async
def get_x_recently_uploaded_or_processed_images(request, app_name, type, index):
    if type == 'free' or 'builtin' in type:
        images = UploadedImage.objects.filter(app_name=app_name,
                                              type=type).order_by('-created_at')[int(index):int(index) + 10]
    else:
        images = UploadedImage.objects.filter(user=request.user, app_name=app_name,
                                              type=type).order_by('-created_at')[int(index):int(index) + 10]

    output = []

    def f(image):
        if image.image and image.thumbnail:
            output.append({'image_url': generate_private_s3_url(image.image.name),
                           'thumbnail_url': generate_private_s3_url(image.thumbnail.name),
                           'thumbnail_name': image.thumbnail.name,
                           'id': image.id
                           })
        else:
            if type != 'for_sale':
                image_url = generate_private_s3_url(image.image_filename)
                thumbnail_url = generate_private_s3_url(image.thumbnail_filename)
            else:
                image_url = generate_private_s3_url(image.image_filename, persistent=False)
                thumbnail_url = generate_private_s3_url(image.thumbnail_filename, persistent=False)

                print('app_name', app_name)
                print('type', type)

                input_image_urls = {"input_image_urls": [image_url, thumbnail_url], "retries": 1}
                resp = async_to_sync(verify_urls)(input_image_urls, quick=True)
                if 'error' in resp:
                    image_url = generate_private_s3_url(image.image_filename, persistent=True)
                    thumbnail_url = generate_private_s3_url(image.thumbnail_filename, persistent=True)
                    input_image_urls = {"input_image_urls": [image_url, thumbnail_url], "retries": 1}
                    resp = async_to_sync(verify_urls)(input_image_urls, quick=True)

                    if 'error' in resp:
                        print('deleting image', image.image_filename, image_url, image.additional_json)
                        image.delete()
                        return
                    else:
                        print('image from persistent storage, skipping deletion')
                        return

            output.append({'image_url': image_url,
                           'thumbnail_url': thumbnail_url,
                           'thumbnail_name': image.thumbnail_filename,
                           'psd': image.additional_json['psd'] if image.additional_json else None,
                           'layers': image.additional_json['layers'] if image.additional_json else None,
                           'id': image.id
                           })

    threads = []
    for image in images:
        t = threading.Thread(target=f, args=(image,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return output


async def delete_image(request, image_id):
    if request.method == 'POST':
        try:
            image = await UploadedImage.objects.aget(id=image_id, user=request.user)
            await image.adelete()
            return HttpResponse('Image deleted')
        except Exception as e:
            print(e)
            return HttpResponse('Image not found')


async def htmx_get_current_credits(request):
    if request.method == 'POST':
        for key, value in request.POST.items():
            if key == 'delay':
                import asyncio
                await asyncio.sleep(int(value))
        return HttpResponse(
            f'Credits: {await get_current_credits_of_user(request.user)}')


async def htmx_get_credits_cost(request, app_name):
    if request.method == 'POST':
        try:
            usage_cost = await UsageCost.objects.aget(name=app_name)
            dollar_cost = f'{(1.99 * usage_cost.cost) / 1000:.3f}'.rstrip('0')

            if usage_cost.cost == 1:
                return HttpResponse(f'{usage_cost.cost} credit')
            return HttpResponse(f'{usage_cost.cost} credits')
        except UsageCost.DoesNotExist:
            return HttpResponse('')

    return HttpResponse('')


async def htmx_get_user_email(request):
    if request.method == 'POST':
        return HttpResponse(
            f'{await get_user_email(request.user)}')


async def htmx_show_recently_uploaded_or_processed_images(request, app_name, type, index):
    if request.method == 'POST':
        print(f'htmx_show_recently_processed_image, request.POST:')
        try:
            recently_processed_images = await get_x_recently_uploaded_or_processed_images(request, app_name, type,
                                                                                          index)

            context = {'recently_processed_images': recently_processed_images,
                       f'recently_processed_image_index': int(index) + len(recently_processed_images),
                       'type': type,
                       'app_name': app_name}

            for key, value in request.POST.items():
                print(f'{key}: {value}')
                if key == 'is_authenticated' and value == 'true':
                    context['is_authenticated'] = True
                elif key == 'is_admin' and value == 'true':
                    context['is_admin'] = True
                else:
                    context[key] = value

            if context.get('template_to_load'):
                return render(request, f'{context["template_to_load"]}.html', context=context)

            return render(request, f'10_recently_uploaded_or_processed_images.html',
                          context=context)
        except Exception as e:
            print(e)
            return HttpResponse('No more images')


async def htmx_clear(request):
    if request.method == 'POST':
        return HttpResponse('')


async def htmx_load_template(request, app_name, template_name):
    if request.method == 'POST':
        print(f'htmx_load_template, {app_name}/{template_name}, request.POST:')

        context = {}
        for key, value in request.POST.items():
            print(f'{key}: {value}')

            if key == 'update_is_authenticated':
                if value == 'yes':
                    context['is_authenticated'] = await is_authenticated(request)
            elif key == 'is_authenticated' and value == 'true':
                context['is_authenticated'] = True
            elif key == 'update_is_admin':
                if value == 'yes':
                    context['is_admin'] = await is_admin(request)
            elif key == 'is_admin' and value == 'true':
                context['is_admin'] = True
            elif key == 'get_social_login_url':
                if value == 'yes':
                    context['social_login_url'] = await provider_login_url(request, 'google')
            else:
                context[key] = value

        if context.get('is_authenticated'):
            if not await is_verified(request.user, True):
                return render(request, 'account/verification_sent.html', context)

        if template_name == 'user_profile':
            profile = await get_user_profile(request.user)
            if profile:
                tokens_count = await EtsyToken.objects.filter(user_profile=profile).acount()
                tokens_waiting = await EtsyToken.objects.filter(user_profile=profile,
                                                                shop_name__exact='waiting for connection').acount()

                if tokens_count > 0 and (tokens_waiting != tokens_count):
                    connected_to_etsy = True
                else:
                    connected_to_etsy = False
                context['connected_to_etsy'] = connected_to_etsy
            else:
                context['connected_to_etsy'] = False

        template_name = template_name.replace('>', '/')

        print('context:', context)

        try:
            if app_name != 'generic':
                return render(request, f'{app_name}/{template_name}.html', context)
            else:
                return render(request, f'{template_name}.html', context)
        except TemplateDoesNotExist:
            return render(request, '404.html', context)

    else:
        return redirect('home')


async def htmx_credits_pack_code(request):
    if request.method == 'GET':
        form = CreditsPackCodeForm()
        return render(request, 'credits_pack_code.html', {'form': form})

    elif request.method == 'POST':
        form = CreditsPackCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['unique_id']
            print(f'code: {code}')
            try:
                credits_pack = await CreditsPack.objects.aget(unique_id=code)
                if await sync_to_async(lambda x: x.bound_to_user is not None)(credits_pack):
                    form.add_error(None, {'unique_id': 'This code has already been used.'})
                    return render(request, 'credits_pack_code.html', {'form': form})
                await lower_credits_of_user(request.user, -credits_pack.credits_amount)
                credits_pack.bound_to_user = request.user
                await credits_pack.asave()
                return render(request, 'credits_pack_code.html',
                              {'form': form, 'credits_added': credits_pack.credits_amount})
            except CreditsPack.DoesNotExist:
                form.add_error(None, {'unique_id': 'Invalid code'})
                return render(request, 'credits_pack_code.html', {'form': form})
        else:
            form.add_error(None, {'unique_id': 'Provide a valid code.'})
            return render(request, 'credits_pack_code.html', {'form': form})


async def htmx_options_form_generic(request, app_name, form_class, model_class):
    if request.method == 'GET':
        if not await is_authenticated(request):
            options_form = form_class()
            return render(request, f'{app_name}/options_form.html',
                          {'options_form': options_form, 'is_authenticated': False})

        options = await model_class.objects.aget_or_create(user=request.user)
        options_form = form_class(instance=options[0])

        return render(request, f'{app_name}/options_form.html',
                      {'options_form': options_form, 'is_authenticated': True})

    elif request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in to change settings.")

        options = await model_class.objects.aget_or_create(user=request.user)
        options_form = form_class(request.POST, instance=options[0])

        if options_form.is_valid():
            print('valid')
            await sync_to_async(options_form.save)()
            return render(request, f'{app_name}/options_form.html',
                          {'options_form': options_form, 'is_authenticated': True})
        else:
            print('invalid')
            return render(request, f'{app_name}/options_form.html',
                          {'options_form': options_form, 'is_authenticated': True})


async def htmx_get_time_taken(request, app_name):
    if request.method == 'POST':
        time_taken_objects = TimeTaken.objects.filter(app_name=app_name)
        if await sync_to_async(time_taken_objects.count)() > 0:
            average_time = await sync_to_async(lambda x: sum([y.time_taken for y in x]) / len(x))(time_taken_objects)
            minimum_time = await sync_to_async(lambda x: min([y.time_taken for y in x]))(time_taken_objects)
            maximum_time = await sync_to_async(lambda x: max([y.time_taken for y in x]))(time_taken_objects)

            return render(request, 'time_taken.html', {'average_time': average_time,
                                                       'minimum_time': minimum_time,
                                                       'maximum_time': maximum_time})

    return HttpResponse('')


@sync_to_async
def provider_login_url(request, provider, **params):
    if isinstance(provider, str):
        adapter = get_adapter()
        provider = adapter.get_provider(request, provider)
    query = dict(params)
    auth_params = query.get("auth_params", None)
    scope = query.get("scope", None)
    process = query.get("process", None)
    if scope == "":
        del query["scope"]
    if auth_params == "":
        del query["auth_params"]
    if "next" not in query:
        next = get_request_param(request, "next")
        if next:
            query["next"] = next
        elif process == "redirect":
            query["next"] = request.get_full_path()
    else:
        if not query["next"]:
            del query["next"]
    # get the login url and append query as url parameters
    return provider.get_login_url(request, **query)


async def set_images_from_server_chosen_option_generic(request, ModelOptions):
    try:
        options = await ModelOptions.objects.aget(user=request.user)
        option_from_post = request.POST.get('option', 'Free to use')
        if type(option_from_post) == list:
            option_from_post = option_from_post[0]

        options.images_from_server_chosen_option = option_from_post
        await options.asave()

        return HttpResponse('saved')
    except Exception as e:
        return HttpResponse(str(e))


async def get_images_from_server_chosen_option_generic(request, ModelOptions, default):
    try:
        options = (await ModelOptions.objects.aget_or_create(user=request.user,
                                                             defaults={'images_from_server_chosen_option': default,
                                                                       'user': request.user}))[0]

        return HttpResponse(json.dumps({'option': options.images_from_server_chosen_option}))
    except Exception as e:
        return HttpResponse(json.dumps({'option': default}))


async def show_svg_search_form(request):
    return render(request, 'show_svg_search_form.html')


async def get_results_from_svgrepo(request):
    try:
        if request.method == 'POST':
            search_term = request.POST.get('search_term', 'magic')
            print('request.POST:', request.POST)

            # url = f'https://api.svgrepo.com/search/?term={search_term}&limit=50'
            url = f'https://api.iconify.design/search?query={search_term}&limit=400'
            if request.POST.get('next'):
                url = request.POST.get('next')
            else:
                def clear_svgrepo_ids():
                    request.session['svgrepo_ids'] = []

                await sync_to_async(clear_svgrepo_ids)()

            response = requests.get(url)

            def get_svgrepo_ids():
                return request.session['svgrepo_ids']

            # icons = [icon for icon in response.json()['icons'] if
            #          icon["id"] not in await sync_to_async(get_svgrepo_ids)()]

            icons = [icon for icon in response.json()['icons'] if
                     icon not in await sync_to_async(get_svgrepo_ids)()]

            # icon_urls = [f'https://www.svgrepo.com/show/{icon["id"]}/{icon["slug"]}.svg' for icon in icons]
            icon_urls = [f'https://api.iconify.design/{icon.split(":")[0]}/{icon.split(":")[1]}.svg' for icon in icons]

            def set_svgrepo_ids():
                # request.session['svgrepo_ids'] += [icon["id"] for icon in icons]
                request.session['svgrepo_ids'] += [icon for icon in icons]

            await sync_to_async(set_svgrepo_ids)()

            output = []
            for i, image in enumerate(icon_urls):
                output.append({'image_url': image,
                               'thumbnail_url': image,
                               # 'thumbnail_name': f'svgrepo_{icons[i]["id"]}',
                               'thumbnail_name': f'svgrepo_{icons[i]}',
                               # 'id': f'svgrepo_{icons[i]["id"]}',
                               'id': f'svgrepo_{icons[i]}',
                               })

            context = {'recently_processed_images': output,
                       f'recently_processed_image_index': int(0) + len(output),
                       'type': 'free',
                       'app_name': 'pattern_maker',
                       # 'next': response.json()['next']
                       'next': None
                       }

            return render(request, f'svgrepo_results.html',
                          context=context)
    except Exception as e:
        print(e)
        # return HttpResponse('Error getting results from svgrepo')
        return HttpResponse('Error getting results from iconify.design')


def incompatible_browser(request):
    return render(request, 'browser_not_compatible.html')


async def verify_urls(input_image_urls, quick=False):
    api_url = 'https://ek1uh52gn1.execute-api.us-east-1.amazonaws.com/default/verify-url'
    api_key = settings.API_KEY_VERIFY_URL

    print('input_image_urls', input_image_urls)

    total_file_size = 0
    try:
        for url in input_image_urls['input_image_urls']:
            waiting_time = 0
            while True:
                print('verify_urls loop')
                head_file_size = await get_file_size_from_url(url)

                if quick:
                    if head_file_size:
                        return {'result': 'ok'}
                    else:
                        return {'error': 'no such file'}

                if head_file_size:
                    break
                else:
                    waiting_time += 2
                    if waiting_time > 20:
                        raise Exception('waiting time exceeded')
                    await asyncio.sleep(2)

            total_file_size += head_file_size
    except Exception as e:
        print('verify urls error', e)

    print('total_file_size', total_file_size)
    if total_file_size < 300:  # MB
        resp = await send_request_to_aws(api_url, api_key, input_image_urls)
    else:
        resp = await aws_invoke_lambda('verify-url', input_image_urls)
    print('verify_url_response', resp)
    return resp


async def verify_url_response(request):
    if request.method == 'POST':
        body_content = json.loads(request.body.decode("utf-8"))
        input_image_urls = {"input_image_urls": [body_content["download_url"]]}
        resp = await verify_urls(input_image_urls)
        print('verify_url_response', resp)
        if resp.get('error'):
            return HttpResponseNotFound(resp['error'])

        return HttpResponse(json.dumps(resp))


async def get_available_credits_pack(request):
    if request.method == 'POST':
        import asyncio
        await asyncio.sleep(0.5)

        email = await get_user_email(request.user)
        credits_pack = await CreditsPack.objects.filter(bound_to_user=None, buyer_email=email).order_by(
            'credits_amount').afirst()

        if not credits_pack:
            return HttpResponse('')

        context = {
            'credits_amount': credits_pack.credits_amount,
            'credits_id': credits_pack.unique_id
        }

        return render(request, 'available_credits_pack.html', context)


async def create_uploaded_image_instance(request):
    if request.method == 'POST':
        try:
            body_content = json.loads(request.body.decode("utf-8"))

            try:
                element_number = body_content['element_name'].split('chosen-images-')[1]
                print('adding image data to session', element_number)

                await set_session_item(request, f'image{element_number}', body_content['image_filename'])
                await set_session_item(request, f'thumbnail{element_number}', body_content['thumbnail_filename'])
            except Exception as e:
                print('error adding image data to session', e)

            await UploadedImage.objects.acreate(user=request.user,
                                                app_name=body_content['app_name'],
                                                type=body_content['type'],
                                                image_filename=get_filename_from_url(body_content['image_filename']),
                                                thumbnail_filename=get_filename_from_url(
                                                    body_content['thumbnail_filename']),
                                                additional_json=body_content.get('additional_json', {})
                                                )

            return HttpResponse('')
        except Exception as e:
            print(e)
            return HttpResponse('')
