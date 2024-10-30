from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.templatetags.static import static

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
                               'design_form': design_form, 'design_preview': design_preview,})


async def htmx_design_form(request):
    if request.method == 'POST':
        print(request.POST)
        ...
        return HttpResponse('OK')
