from asgiref.sync import sync_to_async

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
    options = (await ImageGeneratorOptions.objects.aget_or_create(user=request.user))[0]
    if form.is_valid():
        if await is_authenticated(request):
            print('saving prompt to options')
            options.prompt = form.cleaned_data['prompt']
            print('remove_background:', options.remove_background)
            await options.asave()
    else:
        print('form not valid')

    # return await perform_action_generic(request, 'image_generator', freepik_gen_aws, ImageGeneratorOptions,
    #                                     store_uploaded=False,
    #                                     additional_fields={})

    negative_prompt = ''
    return await perform_action_generic(request, 'image_generator', image_generator_runpod,
                                        ImageGeneratorOptions, store_uploaded=False,
                                        additional_fields={
                                            'prompt': form.cleaned_data.get('prompt'),
                                            'negative_prompt': negative_prompt,
                                            'remove_background': options.remove_background,
                                        })
