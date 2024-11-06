from django.http import HttpResponse

from image_generator.aws_lambda import freepik_gen_aws
from image_generator.models import ImageGeneratorOptions
from image_generator.forms import ImageGeneratorOptionsForm
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'image_generator', ImageGeneratorOptionsForm,
                                           ImageGeneratorOptions)


async def perform_action(request):
    prompt = request.POST.get('prompt', None)
    print('prompt: ', prompt)

    keywords = request.POST.get('keywords', None)
    print('keywords: ', keywords)

    aspect_ratio = request.POST.get('aspect_ratio', None)
    print('aspect_ratio: ', aspect_ratio)

    return await perform_action_generic(request, 'image_generator', freepik_gen_aws, ImageGeneratorOptions,
                                        store_uploaded=False, additional_fields={'keywords': keywords, 'prompt': prompt,
                                                                                 'aspect_ratio': aspect_ratio})