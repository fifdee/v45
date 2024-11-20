import json
import threading
import time

from asgiref.sync import sync_to_async
from django.conf import settings

from django.core.files import File
from django.core.serializers.json import DjangoJSONEncoder
from django.db import transaction, models
from django.forms import fields
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.templatetags.static import static
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

from parent.aws_lambda_generic import aws_invoke_lambda, send_request_to_aws
from parent.views import is_admin
from qr.forms import DesignTemplateForm, DesignTemplateAdminForm
from qr.models import DesignCredits, DesignTemplate


# Create your views here.
@sync_to_async
def get_x_gallery_items(request, index):
    # First filter out drafts in the query itself
    designs = DesignTemplate.objects.exclude(
        name__icontains='draft'
    ).order_by('-created_at')[int(index):int(index) + 10]

    output = []
    for design in designs:
        output.append({
            'name': design.name,
            'description': design.description,
            'id': design.id,
            'image': design.thumbnail,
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
        design = await DesignTemplate.objects.filter(name=design_name).afirst()
    except DesignTemplate.DoesNotExist:
        return redirect('qr:qr_home')

    if await is_admin(request):
        design_form = DesignTemplateAdminForm(instance=design)
    else:
        design_form = DesignTemplateForm(instance=design)

    return render(request, 'qr/qr.html',
                  context={'design_name': design_name, 'design_description': design.description,
                           'design_form': design_form, 'design_preview': design.thumbnail,
                           'is_admin': await is_admin(request),
                           'etsy_link': design.etsy_link, 'zazzle_ids': design.zazzle_ids,
                           'gumroad_link': design.gumroad_link})


async def qr_with_code(request, design_name, code):
    if request.method == 'GET':
        try:
            design = await DesignTemplate.objects.filter(name=design_name).afirst()
            design_credits = await DesignCredits.objects.aget(unique_id=code)
            if design_credits.credits_amount > 0:
                await set_session_item(request, 'code', code)
        except DesignCredits.DoesNotExist:
            return redirect('qr:qr_no_code', design_name=design_name)
        except DesignTemplate.DoesNotExist:
            return redirect('qr:qr_home')

        if await is_admin(request):
            design_form = DesignTemplateAdminForm(instance=design)
        else:
            design_form = DesignTemplateForm(instance=design)

        return render(request, 'qr/qr.html',
                      context={'design_name': design_name, 'code': code, 'design_description': design.description,
                               'design_form': design_form, 'design_preview': design.thumbnail,
                               'credits': design_credits.credits_amount,
                               'is_admin': await is_admin(request),
                               'etsy_link': design.etsy_link, 'zazzle_ids': design.zazzle_ids,
                               'gumroad_link': design.gumroad_link
                               })


async def update_url_field(field_value, fallback_index=0):
    """Helper function to handle URL field updates with fallback logic."""
    if not field_value or field_value[0] == '-':
        return '-'

    # Try secondary index first, fall back to primary index
    value = field_value[1] if len(field_value) > 1 else field_value[fallback_index]

    # If secondary value isn't a URL, use primary value
    if not value.startswith('http'):
        value = field_value[fallback_index]

    return value if value.startswith('http') else None


def convert_value_by_field_type(field, value):
    """Convert value based on field type."""
    if isinstance(field, models.BooleanField):
        print(field, value)
        if 'on' in value:
            return True
        return False

    if isinstance(value, list) and 'on' in value:
        return True

    return value[0] if isinstance(value, list) else value


async def htmx_design_form(request):
    if request.method == 'POST':
        post_data = request.POST.copy()
        body = {'preview_only': post_data.get('preview_only', 'true')}
        body.update(post_data)
        for key, value in body.items():
            if 'on' in value and 'off' in value:
                body[key] = 'on'

        design_template = await DesignTemplate.objects.filter(name=body['name'][0]).afirst()

        admin_info = ''

        if await is_admin(request):
            keys_to_remove = []
            for key, value in body.items():
                if isinstance(value, list):
                    if not value or value[0] == '':
                        keys_to_remove.append(key)

                    try:
                        basename = key.split('_')[0]
                        if basename in keys_to_remove:
                            keys_to_remove.append(key)
                    except:
                        ...

            # Remove the keys after iteration
            for key in keys_to_remove:
                try:
                    body.pop(key)
                except:
                    ...

            try:
                # Handle all fields in a single loop
                for field in design_template._meta.fields:
                    field_name = field.name
                    if field_name in body:
                        if field_name in ['texture',
                                          'thumbnail'] or ('image' in field_name and not 'change_color' in field_name) or field_name == 'logo1' or field_name == 'logo2':
                            value = await update_url_field(body[field_name])
                            if value is not None:
                                setattr(design_template, field_name, value)
                        else:
                            value = convert_value_by_field_type(field, body[field_name])
                            setattr(design_template, field_name, value)

                await design_template.asave()

                admin_info = 'admin settings updated'
            except Exception as e:
                print(f"Error updating design template: {e}")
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

        for key, value in body.items():
            if 'on' in value and 'off' in value:
                body[key] = 'on'

        print(body)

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
