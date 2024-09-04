from parent.models import UsageCost
from parent.views import htmx_options_form_generic, set_images_from_server_chosen_option_generic, \
    get_images_from_server_chosen_option_generic
from parent.views_processing import perform_action_generic, process_authenticated
from image_crop.aws_lambda import image_crop_aws
from image_crop.forms import ImageCropOptionsForm
from image_crop.models import ImageCropOptions


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'image_crop', ImageCropOptionsForm,
                                           ImageCropOptions)


async def perform_action(request):
    print('perform_action')

    return await perform_action_generic(request, 'image_crop', image_crop_aws, ImageCropOptions,
                                        store_uploaded=False)


async def crop_authenticated(images, user_id):
    app_cost_instance = await UsageCost.objects.aget(name='image_crop')
    app_cost = app_cost_instance.cost
    additional_fields = {'user_id': user_id, 'output_image_urls_only': True}

    print('crop_authenticated')

    retries = 5
    while retries > 0:
        output_image_urls = await process_authenticated(None, image_crop_aws, ImageCropOptions, images, [], app_cost,
                                                        'image_crop', False, additional_fields)

        if output_image_urls and len(output_image_urls) > 0 and output_image_urls[0].startswith('https'):
            return output_image_urls

        retries -= 1
        print('retrying cropping')

    raise Exception('Error cropping images')


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, ImageCropOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, ImageCropOptions, 'Image Upscale')
