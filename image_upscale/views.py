from image_upscale.aws_lambda import image_upscale_aws
from image_upscale.forms import ImageUpscaleOptionsForm
from image_upscale.models import ImageUpscaleOptions
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'image_upscale', ImageUpscaleOptionsForm,
                                           ImageUpscaleOptions)


async def perform_action(request):
    return await perform_action_generic(request, 'image_upscale', image_upscale_aws, ImageUpscaleOptions,
                                        store_uploaded=False)
