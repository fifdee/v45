from parent.views import htmx_options_form_generic, set_images_from_server_chosen_option_generic, \
    get_images_from_server_chosen_option_generic
from parent.views_processing import perform_action_generic
from logo.aws_lambda import logo_aws
from logo.forms import LogoOptionsForm
from logo.models import LogoOptions


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'logo', LogoOptionsForm,
                                           LogoOptions)


async def perform_action(request):
    print('perform_action')

    return await perform_action_generic(request, 'logo', logo_aws, LogoOptions,
                                        store_uploaded=False)


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, LogoOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, LogoOptions, 'Circular Design')
