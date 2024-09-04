import io

from image_upscale.runpod import image_upscale_runpod
from image_upscale.forms import ImageUpscaleOptionsForm
from image_upscale.models import ImageUpscaleOptions
from parent.models import UsageCost
from parent.views import htmx_options_form_generic, set_images_from_server_chosen_option_generic, \
    get_images_from_server_chosen_option_generic
from parent.views_processing import perform_action_generic, process_authenticated


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'image_upscale', ImageUpscaleOptionsForm,
                                           ImageUpscaleOptions)


async def perform_action(request):
    return await perform_action_generic(request, 'image_upscale', image_upscale_runpod, ImageUpscaleOptions,
                                        store_uploaded=False)


async def upscale_authenticated(images, user_id):
    app_cost_instance = await UsageCost.objects.aget(name='image_upscale')
    app_cost = app_cost_instance.cost
    additional_fields = {'user_id': user_id, 'output_image_urls_only': True}

    print('upscale_authenticated')

    retries = 5
    while retries > 0:
        output_image_urls = await process_authenticated(None, image_upscale_runpod, ImageUpscaleOptions, images, [],
                                                        app_cost,
                                                        'image_upscale', False, additional_fields)
        if output_image_urls and len(output_image_urls) > 0 and output_image_urls[0].startswith('https'):
            return output_image_urls

        retries -= 1
        print('retrying upscaling')

    raise Exception('Error upscaling images')


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, ImageUpscaleOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, ImageUpscaleOptions, 'Image Generator')
