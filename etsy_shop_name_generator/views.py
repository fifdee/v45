from django.http import HttpResponseBadRequest, HttpResponse

from etsy_shop_name_generator.aws_lambda import etsy_shop_name_generator_aws
from etsy_shop_name_generator.forms import EtsyShopNameGeneratorOptionsForm
from etsy_shop_name_generator.models import EtsyShopNameGeneratorOptions
from parent.utility_functions import get_model_instance_fields_with_values
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic
from parent.views import is_authenticated


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'etsy_shop_name_generator', EtsyShopNameGeneratorOptionsForm,
                                           EtsyShopNameGeneratorOptions)


async def perform_action(request):
    return await perform_action_generic(request, 'etsy_shop_name_generator', etsy_shop_name_generator_aws,
                                        EtsyShopNameGeneratorOptions,
                                        store_uploaded=False)
