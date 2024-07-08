import json

from django.http import HttpResponse

from pattern_maker.aws_lambda import pattern_maker_aws
from parent.views import htmx_options_form_generic, set_images_from_server_chosen_option_generic, \
    get_images_from_server_chosen_option_generic
from parent.views_processing import perform_action_generic
from parent.views_processing import perform_save_to_db_only
from pattern_maker.forms import PatternMakerOptionsForm
from pattern_maker.models import PatternMakerOptions


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'pattern_maker', PatternMakerOptionsForm,
                                           PatternMakerOptions)


async def perform_action(request, additional_fields=None):
    print('perform_action')
    return await perform_action_generic(request, 'pattern_maker', pattern_maker_aws, PatternMakerOptions,
                                        store_uploaded=True, additional_fields=additional_fields)


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, PatternMakerOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, PatternMakerOptions, 'Free to use')
