from pattern_maker.aws_lambda import pattern_maker_aws
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic
from parent.views_processing import perform_upload_only_generic
from pattern_maker.forms import PatternMakerOptionsForm
from pattern_maker.models import PatternMakerOptions


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'pattern_maker', PatternMakerOptionsForm,
                                           PatternMakerOptions)


async def perform_action(request):
    print('perform_action')
    return await perform_action_generic(request, 'pattern_maker', pattern_maker_aws, PatternMakerOptions,
                                        store_uploaded=True)