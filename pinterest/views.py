import base64
import datetime
import uuid

import aiohttp
import pkce
from asgiref.sync import sync_to_async
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.timezone import now

from parent.models import UserProfile
from parent.views import get_user_profile, is_authenticated, is_admin
from pinterest.models import PinterestToken


async def pinterest_content(request):
    if request.method == "POST":
        if await is_authenticated(request):
            user_profile = await get_user_profile(request.user)
            try:
                pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)

                if pinterest_token.access_token == '':
                    return await auth_get_code(request)
                else:
                    res = await refresh_token_if_old(pinterest_token)
                    if 'error' in res:
                        return HttpResponse(res['error'])

                    return render(request, "pinterest/pinterest_content.html",
                                  context={
                                           "is_authenticated": True,
                                           "is_admin": await is_admin(request),
                                  })

            except PinterestToken.DoesNotExist:
                return await auth_get_code(request)
        else:
            return HttpResponse('You need to be logged in to use this feature.')


# Create your views here.
async def auth_get_code(request):
    if request.method == "POST":
        scope = 'boards:write,pins:write'
        user_profile = await get_user_profile(request.user)
        state = f'{user_profile.id}_upr_{uuid.uuid4()}'

        print(f'state: {state}')
        print(f'user profile id: {user_profile.id}')

        pinterest_token, created = await PinterestToken.objects.aget_or_create(
            user_profile=user_profile,
            defaults={
                'state': state,
            })
        pinterest_token.state = state
        await pinterest_token.asave()

        auth_link = f'https://www.pinterest.com/oauth/?client_id={settings.PINTEREST_CLIENT_ID}&response_type=code&redirect_uri={settings.PINTEREST_REDIRECT_URI}' \
                    f'&scope={scope}&state={state}'

        return render(request, "pinterest/pinterest_authenticate.html", context={"auth_link": auth_link})


async def pinterest_sends_code(request):
    if request.method == "GET":
        code = request.GET.get('code')
        state = request.GET.get('state')

        # get user profile id from state
        try:
            user_profile_id = state.split('_upr_')[0]
            print(f'user_profile_id in pinterest response: {user_profile_id}')
        except Exception as e:
            print(f'no user profile id in state: {e}')

        def set_upr():
            try:
                request.session['upr'] = user_profile_id
            except Exception as e:
                print(f'error setting user profile id: {e}')

        await sync_to_async(set_upr)()

        user_profile = await get_user_profile(request.user)
        if type(user_profile) == str and user_profile == '':
            try:
                user_profile = await UserProfile.objects.aget(id=user_profile_id)
            except Exception as e:
                print(f'error getting user profile: {e}')
                return render(request, "pinterest/pinterest_code.html",
                              context={"error": "Error getting user profile. Please try using newer web browser."})

        try:
            pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile, state=state)
            pinterest_token.code = code
            await pinterest_token.asave()
        except PinterestToken.DoesNotExist:
            return render(request, "pinterest/pinterest_code.html", context={"error": "State does not match"})

        return render(request, "pinterest/pinterest_code.html")


async def request_token_with_code(request):
    if request.method == 'POST':
        user_profile = await get_user_profile(request.user)
        if type(user_profile) == str and user_profile == '':
            def get_upr():
                return request.session['upr']

            user_profile = await UserProfile.objects.aget(id=await sync_to_async(get_upr)())

        pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)

        credentials = f"{settings.PINTEREST_CLIENT_ID}:{settings.PINTEREST_CLIENT_SECRET}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()

        data = {
            'grant_type': 'authorization_code',
            'code': pinterest_token.code,
            'redirect_uri': settings.PINTEREST_REDIRECT_URI,
        }

        async with aiohttp.ClientSession() as session:
            api_url = 'https://api.pinterest.com/v5/oauth/token'
            headers = {
                'Authorization': f'Basic {encoded_credentials}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }

            async with session.post(api_url, data=data, headers=headers) as resp:
                server_response = await resp.json()
                print(server_response)
                try:
                    pinterest_token.access_token = server_response['access_token']
                    pinterest_token.refresh_token = server_response['refresh_token']
                    pinterest_token.code = ''
                    pinterest_token.token_age = now()
                    await pinterest_token.asave()
                except KeyError:
                    try:
                        error_description = server_response
                        return HttpResponse(f'Error connecting to Pinterest ({error_description}). Please try again.')
                    except KeyError:
                        return HttpResponse('Error connecting to Pinterest. Please try again.')

        return render(request, "pinterest/pinterest_successful_connection.html")


async def refresh_token_if_old(pinterest_token):
    if now() - pinterest_token.token_age > datetime.timedelta(seconds=pinterest_token.expires_in):
        print('Refreshing token')
        async with aiohttp.ClientSession() as session:
            api_url = 'https://api.pinterest.com/v5/oauth/token'

            credentials = f"{settings.PINTEREST_CLIENT_ID}:{settings.PINTEREST_CLIENT_SECRET}"
            encoded_credentials = base64.b64encode(credentials.encode()).decode()

            headers = {
                'Authorization': f'Basic {encoded_credentials}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }

            data = {
                'grant_type': 'refresh_token',
                'refresh_token': pinterest_token.refresh_token,
                'refresh_on': 'true'
            }
            async with session.post(api_url, data=data, headers=headers) as resp:
                server_response = await resp.json()
                print(server_response)
                try:
                    pinterest_token.access_token = server_response['access_token']
                    pinterest_token.refresh_token = server_response['refresh_token']
                    pinterest_token.token_age = now()
                    await pinterest_token.asave()
                    return {}
                except KeyError:
                    try:
                        error_description = server_response
                    except KeyError:
                        error_description = ''
                    return {'error': f'The app cannot get access to your Pinterest account. '
                                     f'This could happen if you changed your Pinterest password or e-mail address recently. '
                                     f'Click the button above to remove connection connect it once again. '                                     
                                     f'{error_description}'}
    return {}


async def htmx_remove_pinterest(request):
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        current_bound_token = await PinterestToken.objects.aget(user_profile=user_profile)
        await current_bound_token.adelete()

        return render(request, "pinterest/pinterest_token_reload.html")