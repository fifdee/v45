import asyncio
import threading
import time

import django.forms
from asgiref.sync import sync_to_async
from django.http import HttpResponse
from django.shortcuts import render, redirect

from etsy_full_automation.forms import PresetsForm, TargetAppForm
from etsy_full_automation.models import Idea
from etsy_uploader.aws_lambda import etsy_uploader_get_tags_v2_aws, etsy_uploader_get_description_aws
from etsy_uploader.forms import ConnectedShopsForm
from etsy_uploader.models import EtsyToken, EtsyPreset
from etsy_uploader.views import perform_action as etsy_uploader_perform_action
from parent.views import is_admin, get_user_profile
from pattern_maker.views import perform_action as pattern_maker_perform_action

target_apps = ['svg_pattern', 'text_pattern', 'circular_design']
variations_count = 25


async def invoke_designs_creation(request, chosen_images, target_app):
    if target_app == 'svg_pattern':
        print('invoking designs creation - svg_pattern')
        request.POST = request.POST.copy()
        for i, image in enumerate(chosen_images, start=1):
            request.POST[f'image{i}'] = image

        print('request.POST inside designs creation', request.POST)

        coroutines = [pattern_maker_perform_action(request, {'output_image_urls_only': True}) for _ in
                      range(variations_count)]
        results = await asyncio.gather(*coroutines)

        results = [result[0] for result in results]
        print('designs creation results: ', results)
        return results


async def proceed(request):
    print('proceeding')
    data = request.POST

    idea_id = data.get('idea_id')
    user_profile = await get_user_profile(request.user)
    idea = await Idea.objects.aget(id=idea_id, user_profile=user_profile)
    idea.used = True
    await idea.asave()

    preset = await EtsyPreset.objects.aget(name=data.get('preset'), user_profile=user_profile)
    shop = await EtsyToken.objects.aget(shop_name=data.get('shop'), user_profile=user_profile)
    idea = await Idea.objects.aget(id=data.get('idea_id'), user_profile=user_profile)
    target_app = data.get('target_app')

    print('preset name', preset.name)
    print('shop name', shop.shop_name)
    print('idea', idea)
    print('target_app', target_app)

    chosen_images = []
    for i in range(1, 11):
        image = data.get(f'chosen_image_{i}')
        if image:
            chosen_images.append(image)

    print('chosen_images', chosen_images)

    # invoke designs creation using chosen images / icons and target app
    designs_creation_coroutine = invoke_designs_creation(request, chosen_images, target_app)
    # get preset keywords, invoke tags preparation using idea + preset keywords
    tags_preparation_coroutine = etsy_uploader_get_tags_v2_aws({"keywords": preset.keywords, "design": idea.idea})

    designs_urls = await designs_creation_coroutine
    result = await tags_preparation_coroutine
    try:
        preset.title = result['title']
        for i, tag in enumerate(result['tags']):
            setattr(preset, f'tag{i + 1}', tag)

        preset.images_urls = ','.join(designs_urls)
        preset.resize_value = 5000

        description = await etsy_uploader_get_description_aws(
            {'title': result['title'], 'tags': ', '.join(result['tags'])})
        print('description', description)
        preset.short_description = description['description']

        await preset.asave()
    except KeyError:
        print('Full automation: Error getting tags / description')
        return HttpResponse('Error getting tags / description')

    # invoke listing creation
    request.POST = request.POST.copy()
    request.POST['preset_name'] = preset.name
    print('request.POST before listing creation', request.POST)
    await etsy_uploader_perform_action(request)

    return HttpResponse('ok')


async def discard(request):
    if not await is_admin(request):
        return HttpResponse('You are not an admin')

    idea_id = request.POST.get('idea_id')
    user_profile = await get_user_profile(request.user)
    idea = await Idea.objects.aget(id=idea_id, user_profile=user_profile)
    idea.used = True
    await idea.asave()

    print('idea discarded, redirecting')

    return redirect('etsy_full_automation:etsy_full_automation_content')


async def etsy_full_automation_content(request):
    if not await is_admin(request):
        return HttpResponse('You are not an admin')

    context = {}
    user_profile = await get_user_profile(request.user)

    try:
        etsy_tokens = EtsyToken.objects.filter(user_profile=user_profile)
        chosen_shop_name = (await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)).shop_name

        def f(user_profile, idea):
            for i in range(10):
                Idea.objects.create(user_profile=user_profile, target_app=idea.target_app,
                                    target_shop=idea.target_shop, target_preset=idea.target_preset)

        try:
            idea = await Idea.objects.filter(user_profile=user_profile, used=False).alast()
            shop_name = idea.target_shop

            if await Idea.objects.filter(user_profile=user_profile, used=False, target_app=idea.target_app,
                                         target_shop=idea.target_shop, target_preset=idea.target_preset).acount() < 10:
                print('creating ideas')
                threading.Thread(target=f, args=(user_profile, idea), daemon=True).start()

        except Exception as e:
            idea = await Idea.objects.acreate(user_profile=user_profile, target_app='svg_pattern',
                                              target_shop=chosen_shop_name, target_preset='digital_paper')
            shop_name = idea.target_shop
            print('creating ideas')
            threading.Thread(target=f, args=(user_profile, idea), daemon=True).start()

        target_app = idea.target_app
        target_preset = idea.target_preset
        target_preset_id = (await EtsyPreset.objects.aget(user_profile=user_profile, name=target_preset)).id

        # find id of target_shop
        shop_id = (await EtsyToken.objects.aget(shop_name=shop_name, user_profile=user_profile)).shop_id

        connected_shops_form = await sync_to_async(ConnectedShopsForm)(
            initial={'shops': etsy_tokens, 'chosen': shop_id})

        context['connected_shops_form'] = connected_shops_form

        presets = await sync_to_async(EtsyPreset.objects.filter)(user_profile=user_profile)
        presets_form = await sync_to_async(PresetsForm)(initial={'presets': presets, 'chosen': target_preset_id})
        context['presets_form'] = presets_form

        target_app_id = target_apps.index(target_app)

        target_app_form = await sync_to_async(TargetAppForm)(
            initial={'target_apps': target_apps, 'chosen': target_app_id})
        context['target_app_form'] = target_app_form

        context['idea'] = idea

    except Exception as e:
        print(e)
        return HttpResponse(f'Error; {e}')

    return render(request, 'etsy_full_automation/etsy_full_automation_content.html', context=context)
