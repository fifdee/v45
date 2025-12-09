import time
from datetime import timedelta

import aiohttp
from asgiref.sync import sync_to_async
from django.conf import settings
from django.db import transaction
from django.http import HttpResponseBadRequest, HttpResponse
from django.shortcuts import render
from django.utils.timezone import now
from openai import OpenAI

from etsy_shop_name_generator.aws_lambda import etsy_shop_name_generator_aws
from etsy_shop_name_generator.forms import EtsyShopNameGeneratorOptionsForm
from etsy_shop_name_generator.models import EtsyShopNameGeneratorOptions, EtsyShopPhrase, EtsyShopName, \
    CheckShopNameQueue
from parent.utility_functions import get_model_instance_fields_with_values
from parent.views import htmx_options_form_generic
from parent.views_processing import perform_action_generic
from parent.views import is_authenticated


async def htmx_options_form(request):
    return await htmx_options_form_generic(request, 'etsy_shop_name_generator', EtsyShopNameGeneratorOptionsForm,
                                           EtsyShopNameGeneratorOptions)


async def perform_action(request):
    # get keywords from user options or use default
    if not await is_authenticated(request):
        keywords = 'digital,art,printable'
    else:
        options, created = await EtsyShopNameGeneratorOptions.objects.aget_or_create(user=request.user, defaults={
            'search_phrase': 'digital,art,printable'})
        keywords = options.search_phrase

    keywords_list = keywords.split(',')
    keywords = ','.join(sorted(keywords_list))

    # check if keywords in EtsyShopPhrase
    if not await EtsyShopPhrase.objects.filter(search_phrase=keywords).aexists() or await EtsyShopName.objects.filter(
            search_phrase__search_phrase=keywords, taken=False).acount() < 20:
        ideas = await ask_chat_gpt(keywords)
        this_phrase, created = await EtsyShopPhrase.objects.aget_or_create(search_phrase=keywords, defaults={
            'search_phrase': keywords
        })
        for idea in ideas:
            shop_name, shop_name_created = await EtsyShopName.objects.aget_or_create(
                name=idea,
                defaults={
                    'name': idea, 'taken': False
                })
            await sync_to_async(shop_name.search_phrase.add)(this_phrase)

            if not shop_name_created:
                await sync_to_async(shop_name.search_phrase.add)(this_phrase)

            await shop_name.asave()
    else:
        ideas = await sync_to_async(list)(
            EtsyShopName.objects.filter(
                search_phrase__search_phrase=keywords, taken=False).values_list('name', flat=True)
        )

    return render(request, 'etsy_shop_name_generator/ideas.html', {'ideas': ideas, 'initial': True})


async def ask_chat_gpt(keywords):
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    model = "gpt-4o"
    input_task = f"Suggest Etsy shop name. No spaces, no special characters, maximum 20 characters. 40 results. Niche: {keywords}."

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": input_task
            },
        ],
        temperature=1,
    )
    content = response.choices[0].message.content
    print(content)

    ideas = extract_ideas(content)

    return ideas


def extract_ideas(content):
    # Use regex to find all patterns that match the "1. IdeaName", "2. IdeaName", etc.
    pattern = r'\d+\.\s*([^\n]+)'
    import re
    ideas = re.findall(pattern, content)

    # Clean up any leading/trailing whitespace from the ideas
    ideas = [idea.strip() for idea in ideas]
    ideas = [idea for idea in ideas if len(idea) <= 20]

    return ideas


def delete_queue_object(queue_object):
    with transaction.atomic():
        queue_object.delete()


async def delete_old_queue_objects():
    old_queue_objects = await sync_to_async(list)(
        CheckShopNameQueue.objects.filter(created__lt=now() - timedelta(seconds=2)))
    for old_queue_object in old_queue_objects:
        await sync_to_async(delete_queue_object)(old_queue_object)


async def check_availability(request):
    # if not await is_authenticated(request):
    #     return HttpResponseBadRequest('You need to be logged in to check availability.')

    idea = request.POST.get('idea')
    if not idea:
        return HttpResponseBadRequest('No shop name idea provided.')

    queue_object = await CheckShopNameQueue.objects.acreate(shop_name=idea)

    while True:
        await delete_old_queue_objects()

        if await CheckShopNameQueue.objects.acount() > 8:
            time.sleep(2)
            print('check shop name waiting...')
        else:
            try:
                return await fetch_availability(request, idea)

            except Exception as e:
                await delete_old_queue_objects()
                return render(request, 'etsy_shop_name_generator/idea.html', {'idea': idea, 'failed': True})


async def fetch_availability(request, idea):
    async with aiohttp.ClientSession() as session:
        api_url = 'https://openapi.etsy.com/v3/application/shops?shop_name=' + idea

        async with session.get(api_url, headers={
            'x-api-key': f'{settings.ETSY_CLIENT_ID}:{settings.ETSY_CLIENT_SECRET}',
        }) as resp:
            server_response = await resp.json()

        try:
            for result in server_response['results']:
                if result['shop_name'] == idea:
                    shop_name_object = await EtsyShopName.objects.aget(name=idea)
                    shop_name_object.taken = True
                    await shop_name_object.asave()

                    await delete_old_queue_objects()
                    return render(request, 'etsy_shop_name_generator/idea.html', {'idea': idea, 'taken': True})
        except KeyError:
            await delete_old_queue_objects()
            return render(request, 'etsy_shop_name_generator/idea.html', {'idea': idea, 'failed': True})

    await delete_old_queue_objects()
    return render(request, 'etsy_shop_name_generator/idea.html', {'idea': idea, 'taken': False})
