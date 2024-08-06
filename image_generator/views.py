from asgiref.sync import sync_to_async
from django.http import HttpResponseBadRequest, HttpResponse

from image_generator.aws_lambda import freepik_gen_aws
from image_generator.models import ImageGeneratorOptions
from image_generator.forms import ImageGeneratorOptionsForm
from image_generator.runpod import image_generator_runpod
from parent.utility_functions import get_model_instance_fields_with_values
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic
from parent.views import is_authenticated


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'image_generator', ImageGeneratorOptionsForm,
                                           ImageGeneratorOptions)


async def perform_action(request):
    form = ImageGeneratorOptionsForm(request.POST)
    if form.is_valid():
        if await is_authenticated(request):
            options = (await ImageGeneratorOptions.objects.aget_or_create(user=request.user))[0]
            print('saving prompt to options')
            options.prompt = form.cleaned_data['prompt']
            print('remove_background:', options.remove_background)
            prompt = options.prompt
            remove_background = options.remove_background
            await options.asave()
        else:
            print('not authenticated')
            prompt = form.cleaned_data['prompt']
            remove_background = False

        if prompt == '':
            print('prompt cannot be empty')
            return HttpResponse('Prompt cannot be empty')
    else:
        # using re-imagine
        prompt = '...'
        remove_background = False

    # return await perform_action_generic(request, 'image_generator', freepik_gen_aws, ImageGeneratorOptions,
    #                                     store_uploaded=False,
    #                                     additional_fields={})

    negative_prompt = ''
    return await perform_action_generic(request, 'image_generator', image_generator_runpod,
                                        ImageGeneratorOptions, store_uploaded=False,
                                        additional_fields={
                                            'prompt': prompt,
                                            'negative_prompt': negative_prompt,
                                            'remove_background': remove_background,
                                        })
