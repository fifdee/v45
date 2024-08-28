from asgiref.sync import sync_to_async
from django.http import HttpResponseBadRequest, HttpResponse

from image_generator.aws_lambda import freepik_gen_aws
from image_generator.models import ImageGeneratorOptions
from image_generator.forms import ImageGeneratorOptionsForm
from image_generator.runpod import image_generator_runpod
from parent.models import UsageCost
from parent.utility_functions import get_model_instance_fields_with_values
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic
from parent.views import is_authenticated


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'image_generator', ImageGeneratorOptionsForm,
                                           ImageGeneratorOptions)


async def perform_action(request):
    if not await is_authenticated(request):
        number_results = 1
    else:
        options, created = await ImageGeneratorOptions.objects.aget_or_create(user=request.user)
        number_results = options.number_results

    usage_cost = await UsageCost.objects.aget(name='image_generator')
    app_cost = int(usage_cost.cost) * int(number_results)

    print('results to generate:', number_results)

    return await perform_action_generic(request, 'image_generator', freepik_gen_aws, ImageGeneratorOptions,
                                        store_uploaded=False, additional_fields={}, app_cost=app_cost)

    # negative_prompt = ''
    # return await perform_action_generic(request, 'image_generator', image_generator_runpod,
    #                                     ImageGeneratorOptions, store_uploaded=False,
    #                                     additional_fields={
    #                                         'prompt': prompt,
    #                                         'negative_prompt': negative_prompt,
    #                                         'remove_background': remove_background,
    #                                     })
