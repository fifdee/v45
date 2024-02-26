import aiohttp
import pkce as pkce
import uuid

from django.http import HttpResponse
from django.shortcuts import render
from django.conf import settings
from django.utils.timezone import now

from parent.views import get_user_profile, specific_page
from .models import EtsyToken


async def etsy_uploader(request):
    return await specific_page(request, 'etsy_uploader', 'etsy_uploader')


async def etsy_authenticate_link(request):
    if request.method == "POST":
        state = uuid.uuid4()
        code_verifier, code_challenge = pkce.generate_pkce_pair()
        scope = 'listings_w%20shops_r'
        user_profile = await get_user_profile(request.user)

        etsy_token, created = await EtsyToken.objects.aget_or_create(user_profile=user_profile, defaults={
            'user_profile': request.user.userprofile,
            'state': state,
            'code_verifier': code_verifier,
            'code_challenge': code_challenge,
        })
        etsy_token.state = state
        etsy_token.code_verifier = code_verifier
        etsy_token.code_challenge = code_challenge
        await etsy_token.asave()

        auth_link = f'https://www.etsy.com/oauth/connect?client_id={settings.ETSY_CLIENT_ID}&response_type=code&redirect_uri={settings.ETSY_REDIRECT_URI}' \
                    f'&scope={scope}&state={state}&code_challenge={code_challenge}&code_challenge_method=S256'

        return render(request, "etsy_uploader/etsy_authenticate.html", context={"auth_link": auth_link})


async def etsy_sends_code(request):
    if request.method == "GET":
        code = request.GET.get('code')
        state = request.GET.get('state')
        user_profile = await get_user_profile(request.user)
        try:
            etsy_token = await EtsyToken.objects.aget(user_profile=user_profile, state=state)
        except EtsyToken.DoesNotExist:
            return render(request, "etsy_uploader/etsy_code.html", context={"error": "State does not match"})

        return render(request, "etsy_uploader/etsy_code.html", context={"code": code})


async def request_token_with_code(request):
    if request.method == 'POST':
        code = request.POST.get('code')
        print('code:', code)
        user_profile = await get_user_profile(request.user)
        etsy_token = await EtsyToken.objects.aget(user_profile=user_profile)
        data = {
            'grant_type': 'authorization_code',
            'client_id': settings.ETSY_CLIENT_ID,
            'client_secret': settings.ETSY_CLIENT_SECRET,
            'code': code,
            'redirect_uri': settings.ETSY_REDIRECT_URI,
            'code_verifier': etsy_token.code_verifier,
        }

        async with aiohttp.ClientSession() as session:
            api_url = 'https://api.etsy.com/v3/public/oauth/token'
            async with session.post(api_url, data=data) as resp:
                server_response = await resp.json()
                print(server_response)
                try:
                    etsy_token.access_token = server_response['access_token']
                    etsy_token.refresh_token = server_response['refresh_token']
                    etsy_token.token_age = now()
                    await etsy_token.asave()
                except KeyError:
                    try:
                        error_description = server_response['error_description']
                        return HttpResponse(f'Error connecting to Etsy ({error_description}). Please try again.')
                    except KeyError:
                        return HttpResponse('Error connecting to Etsy. Please try again.')

        return render(request, "etsy_uploader/etsy_successful_connection.html")