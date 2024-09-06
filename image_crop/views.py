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


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, ImageCropOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, ImageCropOptions, 'Image Upscale')
