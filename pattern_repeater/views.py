from parent.views import htmx_options_form_generic, set_images_from_server_chosen_option_generic, \
    get_images_from_server_chosen_option_generic
from parent.views_processing import perform_action_generic
from pattern_repeater.aws_lambda import pattern_repeater_aws
from pattern_repeater.forms import PatternRepeaterOptionsForm
from pattern_repeater.models import PatternRepeaterOptions


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'pattern_repeater', PatternRepeaterOptionsForm,
                                           PatternRepeaterOptions)


async def perform_action(request):
    print('perform_action')
    return await perform_action_generic(request, 'pattern_repeater', pattern_repeater_aws, PatternRepeaterOptions,
                                        store_uploaded=False)


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, PatternRepeaterOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, PatternRepeaterOptions, 'Seamless Pattern Maker')
