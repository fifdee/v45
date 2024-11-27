import json
import threading
import time

from asgiref.sync import sync_to_async
from django.conf import settings
from django.core.exceptions import FieldDoesNotExist

from django.core.files import File
from django.core.serializers.json import DjangoJSONEncoder
from django.db import transaction, models
from django.db.models import Q, Sum
from django.forms import fields
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.templatetags.static import static
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

from parent.aws_lambda_generic import aws_invoke_lambda, send_request_to_aws
from parent.views import is_admin
from qr.forms import DesignTemplateForm, DesignTemplateAdminForm
from qr.models import DesignCredits, DesignTemplate

from django.db.models import Q
from asgiref.sync import sync_to_async
from typing import List, Dict, Set
import re


def get_search_terms(query: str) -> List[str]:
    """
    Split search query into individual terms and clean them.
    """
    # Split on spaces and remove empty strings
    return [term.strip().lower() for term in query.split() if term.strip()]


@sync_to_async
def perform_search(search_query: str) -> List[Dict]:
    """
    Perform the database search operation synchronously.
    Rules:
    1. All search terms must be present in the result
    2. Terms can match parts of words
    3. Terms can be in any order
    4. Terms must all match for a result to be included
    """
    # Get individual search terms
    search_terms = get_search_terms(search_query)

    if not search_terms:
        return list(DesignTemplate.objects.exclude(
            name__icontains='draft'
        ).order_by('-created_at')[:10].values(
            'name', 'description', 'id', 'thumbnail'
        ))

    # Build a query that requires ALL terms to be present
    # Each term can match either name or description
    base_query = Q()
    for term in search_terms:
        term_query = (
                Q(name__icontains=term) |
                Q(description__icontains=term)
        )
        base_query &= term_query  # Using AND to require all terms

    # Perform the search
    results = DesignTemplate.objects.exclude(
        name__icontains='draft'
    ).filter(
        base_query
    ).order_by('-created_at')[:10]

    # Convert to list format with match info
    return [
        {
            'name': design.name,
            'description': design.description,
            'id': design.id,
            'image': design.thumbnail,
            'matches': _find_matches(design, search_terms)
        }
        for design in results
    ]


def _find_matches(design: object, search_terms: List[str]) -> Dict[str, Set[str]]:
    """
    Find which fields matched which search terms.
    Useful for debugging and potentially highlighting matches.
    """
    matches = {'name': set(), 'description': set()}

    for term in search_terms:
        if term.lower() in design.name.lower():
            matches['name'].add(term)
        if term.lower() in design.description.lower():
            matches['description'].add(term)

    return matches


async def htmx_search_gallery(request):
    if request.method == 'POST':
        try:
            search_query = request.POST.get('search', '').strip()

            # If search is empty, return first page of results
            if not search_query:
                gallery_items = await get_x_gallery_items(request, 0)
            else:
                # Perform search using sync_to_async wrapper
                gallery_items = await perform_search(search_query)

            context = {
                'gallery_items': gallery_items,
                'gallery_item_index': len(gallery_items),
                'search_query': search_query if search_query else None
            }

            return render(request, 'qr/x_gallery_items.html', context=context)

        except Exception as e:
            print(f"Search error: {e}")
            import traceback
            print(traceback.format_exc())
            return HttpResponse('Error performing search')


@sync_to_async
def get_x_gallery_items(request, index):
    # First filter out drafts in the query itself
    designs = DesignTemplate.objects.exclude(
        name__icontains='draft'
    ).order_by('-created_at')[int(index):int(index) + 18]

    output = []
    for design in designs:
        output.append({
            'name': design.name,
            'description': design.description,
            'id': design.id,
            'image': design.thumbnail,
        })

    return output


@sync_to_async
def set_session_item(request, key, value):
    request.session[key] = value


@sync_to_async
def get_session_item(request, key):
    return request.session.get(key)


async def htmx_show_gallery_items(request, index):
    if request.method == 'POST':
        print(f'htmx_show_gallery_items')
        try:
            gallery_items = await get_x_gallery_items(request, index)

            context = {
                'gallery_items': gallery_items,
                f'gallery_item_index': int(index) + len(gallery_items),
            }

            return render(request, f'qr/x_gallery_items.html',
                          context=context)
        except Exception as e:
            print(e)
            return HttpResponse('No more gallery items')


async def qr_home(request):
    if request.method == 'GET':
        return render(request, 'qr/qr.html', context={})


async def qr_no_code(request, design_name):
    try:
        design = await DesignTemplate.objects.filter(name=design_name).afirst()
    except DesignTemplate.DoesNotExist:
        return redirect('qr:qr_home')

    if await get_session_item(request, 'code'):
        return redirect('qr:qr_with_code', design_name=design_name, code=await get_session_item(request, 'code'))

    print(f'QR: visiting design {design_name}, no code')

    if await is_admin(request):
        design_form = DesignTemplateAdminForm(instance=design)
    else:
        design_form = DesignTemplateForm(instance=design)

    return render(request, 'qr/qr.html',
                  context={'design_name': design_name, 'design_description': design.description,
                           'design_form': design_form, 'design_preview': design.thumbnail,
                           'is_admin': await is_admin(request),
                           'etsy_link': design.etsy_link, 'zazzle_ids': design.zazzle_ids,
                           'gumroad_link': design.gumroad_link})


async def qr_with_code(request, design_name, code):
    if request.method == 'GET':
        try:
            design = await DesignTemplate.objects.filter(name=design_name).afirst()
            design_credits = await DesignCredits.objects.aget(unique_id=code)
            if design_credits.credits_amount > 0:
                await set_session_item(request, 'code', code)

            unlocked_designs = await sync_to_async(list)(
                DesignCredits.objects.filter(buyer_email=design_credits.buyer_email).values_list('design_template_name', flat=True)
            )
            print('unlocked_designs', unlocked_designs)

            def get_credits_amount():
                return DesignCredits.objects.filter(buyer_email=design_credits.buyer_email).aggregate(
                    total_credits=Sum('credits_amount'))['total_credits']
            credits_amount = await sync_to_async(get_credits_amount)()

        except DesignCredits.DoesNotExist:
            return redirect('qr:qr_no_code', design_name=design_name)
        except DesignTemplate.DoesNotExist:
            return redirect('qr:qr_home')

        if not design:
            return redirect('qr:qr_home')

        print(f'QR: visiting design {design_name}, {design_credits.buyer_email}')

        if await is_admin(request):
            design_form = DesignTemplateAdminForm(instance=design)
        else:
            design_form = DesignTemplateForm(instance=design)

        return render(request, 'qr/qr.html',
                      context={'design_name': design_name, 'code': code, 'design_description': design.description,
                               'design_form': design_form, 'design_preview': design.thumbnail,
                               'credits': credits_amount,
                               'unlocked_designs': unlocked_designs,
                               'is_admin': await is_admin(request),
                               'etsy_link': design.etsy_link, 'zazzle_ids': design.zazzle_ids,
                               'gumroad_link': design.gumroad_link
                               })


async def update_url_field(field_value, fallback_index=0):
    """Helper function to handle URL field updates with fallback logic."""
    if not field_value or field_value[0] == '-':
        return '-'

    # Try secondary index first, fall back to primary index
    value = field_value[1] if len(field_value) > 1 else field_value[fallback_index]

    # If secondary value isn't a URL, use primary value
    if not value.startswith('http'):
        value = field_value[fallback_index]

    return value if value.startswith('http') else None


def convert_value_by_field_type(field, value):
    """Convert value based on field type."""
    if isinstance(field, models.BooleanField):
        print(field, value)
        if 'on' in value:
            return True
        return False

    if isinstance(value, list) and 'on' in value:
        return True

    return value[0] if isinstance(value, list) else value


async def htmx_design_form(request):
    if request.method == 'POST':
        post_data = request.POST.copy()
        body = {'preview_only': post_data.get('preview_only', 'true')}
        body.update(post_data)
        for key, value in body.items():
            if 'on' in value and 'off' in value:
                body[key] = 'on'

        design_template = await DesignTemplate.objects.filter(name=body['name'][0]).afirst()

        admin_info = ''

        if await is_admin(request):
            keys_to_remove = []
            for key, value in body.items():
                if isinstance(value, list):
                    if not value or value[0] == '':
                        keys_to_remove.append(key)

                    try:
                        basename = key.split('_')[0]
                        if basename in keys_to_remove:
                            keys_to_remove.append(key)
                    except:
                        ...

            # Remove the keys after iteration
            for key in keys_to_remove:
                try:
                    body.pop(key)
                except:
                    ...

            try:
                # Handle all fields in a single loop
                for field in design_template._meta.fields:
                    field_name = field.name
                    if field_name in body:
                        if field_name in ['texture',
                                          'thumbnail'] or (
                                'image' in field_name and not 'change_color' in field_name) or field_name == 'logo1' or field_name == 'logo2':
                            value = await update_url_field(body[field_name])
                            if value is not None:
                                setattr(design_template, field_name, value)
                        else:
                            value = convert_value_by_field_type(field, body[field_name])
                            setattr(design_template, field_name, value)

                await design_template.asave()

                admin_info = 'admin settings updated'
            except Exception as e:
                print(f"Error updating design template: {e}")
                admin_info = str(e)

        try:
            t1 = time.time()
            endpoint = 'https://t7pezf89bh.execute-api.us-east-1.amazonaws.com/default/qr-designs-preview'
            key = settings.API_KEY_QR_DESIGNS_PREVIEW

            result = await send_request_to_aws(endpoint, key, body)

            # result = await aws_invoke_lambda('qr-designs-preview', body)
            print(f'time to complete: {time.time() - t1}')
            design_preview = result['image_urls'][0]
            error = None
        except Exception as e:
            print(e)
            design_preview = None
            error = str(e)

        try:
            credits = await DesignCredits.objects.aget(unique_id=body['credits_code'][0])
            def get_credits_amount():
                return DesignCredits.objects.filter(buyer_email=credits.buyer_email).aggregate(
                    total_credits=Sum('credits_amount'))['total_credits']
            credits_amount = await sync_to_async(get_credits_amount)()
            # credits_amount = credits.credits_amount

            unlocked_designs = await sync_to_async(list)(
                DesignCredits.objects.filter(buyer_email=credits.buyer_email).values_list(
                    'design_template_name', flat=True)
            )
            print('unlocked_designs', unlocked_designs)
        except Exception as e:
            credits_amount = 0
            unlocked_designs = []

        return render(request, 'qr/design_preview_image.html',
                      {"design_preview": design_preview, "error": error, "admin_info": admin_info,
                       "credits": credits_amount, 'etsy_link': design_template.etsy_link, 'unlocked_designs': unlocked_designs,
                       'zazzle_ids': design_template.zazzle_ids, 'gumroad_link': design_template.gumroad_link,
                       'design_name': design_template.name})


@sync_to_async
def lower_credits(code, value):
    with transaction.atomic():
        design_credits = DesignCredits.objects.select_for_update().get(unique_id=code)
        design_credits.credits_amount -= value
        design_credits.save()


@ensure_csrf_cookie
@require_http_methods(["POST"])
async def download_high_res_qr(request):
    try:
        # Get form data
        post_data = request.POST.copy()
        body = {}
        body.update(post_data)
        code = body['credits_code'][0]

        for key, value in body.items():
            if 'on' in value and 'off' in value:
                body[key] = 'on'

        if await is_admin(request):
            body = clean_dictionary(body)

        print(body)

        try:
            physical = body['physical'][0]
        except KeyError:
            physical = None

        if not physical:
            design_credits = await DesignCredits.objects.aget(unique_id=code)

            def get_credits_amount():
                return DesignCredits.objects.filter(buyer_email=design_credits.buyer_email).aggregate(
                    total_credits=Sum('credits_amount'))['total_credits']
            credits_amount = await sync_to_async(get_credits_amount)()

            if credits_amount < 1:
                raise Exception("Not enough credits")

            await lower_credits(code, 1)

        endpoint = 'https://t7pezf89bh.execute-api.us-east-1.amazonaws.com/default/qr-designs-preview'
        key = settings.API_KEY_QR_DESIGNS_PREVIEW

        result = await send_request_to_aws(endpoint, key, body)

        try:
            url = result['image_urls'][0] if not physical else None
        except KeyError:
            await lower_credits(code, -1)
            print('error response: ', result)
            return JsonResponse({'error': 'Error generating 300 DPI image'})

        zazzle_links = result['zazzle_links']

        if code:
            design_credits = await DesignCredits.objects.aget(unique_id=code)

            def get_credits_amount():
                return DesignCredits.objects.filter(buyer_email=design_credits.buyer_email).aggregate(
                    total_credits=Sum('credits_amount'))['total_credits']

            credits_amount = await sync_to_async(get_credits_amount)()
        else:
            credits_amount = 0

        print('high res url: ', url)
        print('zazzle links: ', zazzle_links)

        return JsonResponse({
            'success': True,
            'url': url,
            'zazzle_links': zazzle_links,
            'credits': credits_amount
        })

    except Exception as e:
        if not request.POST.get('physical'):
            # return credits
            code = request.POST['credits_code'][0]
            await lower_credits(code, -1)  # results in +1

        print(f"Download error: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def clean_dictionary(body):
    # Make a copy to avoid modifying the original
    body = body.copy()

    # First pass: identify base keys to remove
    base_keys_to_remove = set()
    for key, value in body.items():
        if '_' not in key:  # This is a base key
            if isinstance(value, list) and (not value or value[0] == ''):
                base_keys_to_remove.add(key)

    # Second pass: collect all related keys
    keys_to_remove = set()
    for key in body:
        try:
            basename = key.split('_')[0]
            if basename in base_keys_to_remove:
                keys_to_remove.add(key)
        except:
            continue

    # Special handling for URL fields - don't remove if they have valid URLs
    url_fields = ['texture', 'thumbnail', 'qrcode1_image', 'logo1']
    for field in url_fields:
        if field in keys_to_remove:
            urls = body.get(field, [''])
            if isinstance(urls, list) and any(url.startswith('http') for url in urls):
                keys_to_remove.discard(field)
                # Also keep related fields
                basename = field.split('_')[0]
                keys_to_remove = {k for k in keys_to_remove
                                  if not k.startswith(basename)}

    # Remove the keys
    for key in keys_to_remove:
        body.pop(key, None)  # Using pop with None as default to avoid KeyError

    return body
