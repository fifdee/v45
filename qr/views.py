import json
import time

from django.conf import settings
from django.core.files import File
from django.core.serializers.json import DjangoJSONEncoder
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.templatetags.static import static

from parent.aws_lambda_generic import aws_invoke_lambda, send_request_to_aws
from parent.views import is_admin
from qr.forms import DesignTemplateForm
from qr.models import DesignCredits, DesignTemplate


# Create your views here.
async def qr_home(request):
    if request.method == 'GET':
        ...
        return render(request, 'qr/qr.html', context={})


async def qr_no_code(request, design_name):
    try:
        design = await DesignTemplate.objects.aget(name=design_name)
    except DesignTemplate.DoesNotExist:
        return redirect('qr:qr_home')

    design_form = DesignTemplateForm(instance=design)
    design_preview = static(f'designs/{design_name}.jpg')

    return render(request, 'qr/qr.html',
                  context={'design_name': design_name, 'design_description': design.description,
                           'design_form': design_form, 'design_preview': design_preview,
                           'is_admin': await is_admin(request)})


async def qr_with_code(request, design_name, code):
    if request.method == 'GET':
        try:
            design = await DesignTemplate.objects.aget(name=design_name)
            design_credits = await DesignCredits.objects.aget(unique_id=code)
        except DesignCredits.DoesNotExist:
            return redirect('qr:qr_no_code', design_name=design_name)
        except DesignTemplate.DoesNotExist:
            return redirect('qr:qr_home')

        design_form = DesignTemplateForm(instance=design)
        design_preview = static(f'designs/{design_name}.jpg')

        return render(request, 'qr/qr.html',
                      context={'design_name': design_name, 'code': code, 'design_description': design.description,
                               'design_form': design_form, 'design_preview': design_preview,
                               'is_admin': await is_admin(request)})


async def htmx_design_form(request):
    if request.method == 'POST':
        post_data = request.POST.copy()

        print(post_data)

        body = {'preview_only': True}
        body.update(post_data)

        admin_info = ''
        if await is_admin(request):
            try:
                design_template = await DesignTemplate.objects.aget(name=body['name'][0])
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

        return render(request, 'qr/design_preview_image.html',
                      {"design_preview": design_preview, "error": error, "admin_info": admin_info})