import time

from django.conf import settings
from django.core.files import File
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.templatetags.static import static

from parent.aws_lambda_generic import aws_invoke_lambda, send_request_to_aws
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
                           'design_form': design_form, 'design_preview': design_preview})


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
                               'design_form': design_form, 'design_preview': design_preview, })


async def htmx_design_form(request):
    if request.method == 'POST':
        post_data = request.POST.copy()

        # Identify keys associated with file uploads
        file_keys = [key for key in post_data.keys() if isinstance(post_data[key], File)]

        # Remove file keys from post_data
        for key in file_keys:
            del post_data[key]

        print(post_data)

        body = {'preview_only': True}
        body.update(post_data)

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
                      {"design_preview": design_preview, "error": error})
