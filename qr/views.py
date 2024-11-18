import json
import threading
import time

from asgiref.sync import sync_to_async
from django.conf import settings
from django.core.files import File
from django.core.serializers.json import DjangoJSONEncoder
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.templatetags.static import static
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

from parent.aws_lambda_generic import aws_invoke_lambda, send_request_to_aws
from parent.views import is_admin
from qr.forms import DesignTemplateForm
from qr.models import DesignCredits, DesignTemplate


# Create your views here.
@sync_to_async
def get_x_gallery_items(request, index):
    designs = DesignTemplate.objects.filter().order_by('-created_at')[int(index):int(index) + 10]

    output = []
    for design in designs:
        if not 'draft' in design.name:
            output.append({'name': design.name,
                           'description': design.description,
                           'id': design.id,
                           'image': static(f'designs/{design.name}.jpg'),
                           })

    return output

@sync_to_async
def set_session_item(request, key, value):
    request.session[key] = value

@sync_to_async
def get_session_item(request, key):
    return request.session.get(key)


async def htmx_show_gallery_items(request, index):
    if request.method == 'POST':
        print(f'htmx_show_gallery_items')
        try:
            gallery_items = await get_x_gallery_items(request, index)

            context = {
                'gallery_items': gallery_items,
                f'gallery_item_index': int(index) + len(gallery_items),
            }

            return render(request, f'qr/x_gallery_items.html',
                          context=context)
        except Exception as e:
            print(e)
            return HttpResponse('No more gallery items')


async def qr_home(request):
    if request.method == 'GET':
        return render(request, 'qr/qr.html', context={})


async def qr_no_code(request, design_name):
    if await get_session_item(request, 'code'):
        return redirect('qr:qr_with_code', design_name=design_name, code=await get_session_item(request, 'code'))

    try:
        design = await DesignTemplate.objects.aget(name=design_name)
    except DesignTemplate.DoesNotExist:
        return redirect('qr:qr_home')

    design_form = DesignTemplateForm(instance=design)
    design_preview = static(f'designs/{design_name}.jpg')

    return render(request, 'qr/qr.html',
                  context={'design_name': design_name, 'design_description': design.description,
                           'design_form': design_form, 'design_preview': design_preview,
                           'is_admin': await is_admin(request),
                           'etsy_link': design.etsy_link, 'zazzle_ids': design.zazzle_ids,
                           'gumroad_link': design.gumroad_link})


async def qr_with_code(request, design_name, code):
    if request.method == 'GET':
        try:
            design = await DesignTemplate.objects.aget(name=design_name)
            design_credits = await DesignCredits.objects.aget(unique_id=code)
            if design_credits.credits_amount > 0:
                await set_session_item(request, 'code', code)
        except DesignCredits.DoesNotExist:
            return redirect('qr:qr_no_code', design_name=design_name)
        except DesignTemplate.DoesNotExist:
            return redirect('qr:qr_home')

        design_form = DesignTemplateForm(instance=design)
        design_preview = static(f'designs/{design_name}.jpg')

        return render(request, 'qr/qr.html',
                      context={'design_name': design_name, 'code': code, 'design_description': design.description,
                               'design_form': design_form, 'design_preview': design_preview,
                               'credits': design_credits.credits_amount,
                               'is_admin': await is_admin(request),
                               'etsy_link': design.etsy_link, 'zazzle_ids': design.zazzle_ids,
                               'gumroad_link': design.gumroad_link
                               })


async def htmx_design_form(request):
    if request.method == 'POST':
        post_data = request.POST.copy()
        body = {'preview_only': post_data.get('preview_only', 'true')}
        body.update(post_data)

        design_template = await DesignTemplate.objects.aget(name=body['name'][0])

        admin_info = ''
        if await is_admin(request):
            try:
                texture = '-' if len(body['texture']) in [0, 1] else body['texture'][1]
                if not texture.startswith('http'):
                    texture = body['texture'][0]
                if texture.startswith('http'):
                    design_template.texture = texture
                design_template.name = body['name'][0]

                # Iterate over all fields of the model
                for field in DesignTemplate._meta.fields:
                    field_name = field.name
                    # Check if the field name contains "_v_"
                    if "_v_" in field_name:
                        # Get the corresponding value from the body if it exists
                        if field_name in body:
                            # Update the field with the new value from the body
                            setattr(design_template, field_name, body[field_name][0])

                await design_template.asave()
                admin_info = 'admin settings updated'
            except Exception as e:
                print(e)
                admin_info = str(e)

        try:
            t1 = time.time()
            endpoint = 'https://t7pezf89bh.execute-api.us-east-1.amazonaws.com/default/qr-designs-preview'
            key = settings.API_KEY_QR_DESIGNS_PREVIEW

            result = await send_request_to_aws(endpoint, key, body)

            # result = await aws_invoke_lambda('qr-designs-preview', body)
            print(f'time to complete: {time.time() - t1}')
            design_preview = result['image_urls'][0]
            error = None
        except Exception as e:
            print(e)
            design_preview = None
            error = str(e)

        try:
            credits = await DesignCredits.objects.aget(unique_id=body['credits_code'][0])
            credits_amount = credits.credits_amount
        except Exception as e:
            credits_amount = 0

        return render(request, 'qr/design_preview_image.html',
                      {"design_preview": design_preview, "error": error, "admin_info": admin_info,
                       "credits": credits_amount, 'etsy_link': design_template.etsy_link,
                       'zazzle_ids': design_template.zazzle_ids, 'gumroad_link': design_template.gumroad_link})


@sync_to_async
def lower_credits(code, value):
    with transaction.atomic():
        design_credits = DesignCredits.objects.select_for_update().get(unique_id=code)
        design_credits.credits_amount -= value
        design_credits.save()


@ensure_csrf_cookie
@require_http_methods(["POST"])
async def download_high_res_qr(request):
    try:
        # Get form data
        post_data = request.POST.copy()
        body = {}
        body.update(post_data)
        code = body['credits_code'][0]

        try:
            physical = body['physical'][0]
        except KeyError:
            physical = None

        if not physical:
            design_credits = await DesignCredits.objects.aget(unique_id=code)
            if design_credits.credits_amount < 1:
                raise Exception("Not enough credits")

            await lower_credits(code, 1)

        endpoint = 'https://t7pezf89bh.execute-api.us-east-1.amazonaws.com/default/qr-designs-preview'
        key = settings.API_KEY_QR_DESIGNS_PREVIEW

        result = await send_request_to_aws(endpoint, key, body)

        url = result['image_urls'][0] if not physical else None
        zazzle_links = result['zazzle_links']

        if code:
            design_credits = await DesignCredits.objects.aget(unique_id=code)
            credits = design_credits.credits_amount
        else:
            credits = 0

        print('high res url: ', url)
        print('zazzle links: ', zazzle_links)

        return JsonResponse({
            'success': True,
            'url': url,
            'zazzle_links': zazzle_links,
            'credits': credits
        })

    except Exception as e:
        if not request.POST.get('physical'):
            # return credits
            code = request.POST['credits_code'][0]
            await lower_credits(code, -1)  # results in +1

        print(f"Download error: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
