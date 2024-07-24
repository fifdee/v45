from background_remover.aws_lambda import remove_background_aws
from background_remover.runpod import background_remover_runpod
from background_remover.forms import BackgroundRemoverOptionsForm
from background_remover.models import BackgroundRemoverOptions
from parent.views import htmx_options_form_generic, set_images_from_server_chosen_option_generic, \
    get_images_from_server_chosen_option_generic
from parent.views_processing import perform_action_generic


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'background_remover', BackgroundRemoverOptionsForm,
                                           BackgroundRemoverOptions)


async def perform_action(request):
    return await perform_action_generic(request, 'background_remover', background_remover_runpod,
                                        BackgroundRemoverOptions, store_uploaded=False)


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, BackgroundRemoverOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, BackgroundRemoverOptions, 'Image Generator')
