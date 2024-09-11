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
from pinterest.forms import PinterestBoardsForm, PinterestNoBannerForm
from pinterest.models import PinterestToken


async def pinterest_content(request):
    if request.method == "POST":
        if await is_authenticated(request):
            short = request.POST.get('short', None)

            user_profile = await get_user_profile(request.user)
            try:
                pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)

                if pinterest_token.access_token == '':
                    return await auth_get_code(request)
                else:
                    res = await refresh_token_if_old(pinterest_token)
                    if 'error' in res:
                        return render(request, "pinterest/pinterest_content.html",
                                      context={
                                          "is_authenticated": True,
                                          "is_admin": await is_admin(request),
                                          "short": True if short else False,
                                          "error": res['error']
                                      })

                    pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)
                    boards_res = await get_boards(pinterest_token)
                    if 'error' in boards_res:
                        return HttpResponse(boards_res['error'])

                    boards_form = await sync_to_async(PinterestBoardsForm)(
                        initial={'boards': boards_res['boards'],
                                 'chosen': boards_res['chosen_board']})

                    no_banner_form = await sync_to_async(PinterestNoBannerForm)(
                        instance=pinterest_token)

                    return render(request, "pinterest/pinterest_content.html",
                                  context={
                                      "boards_form": boards_form,
                                      "no_banner_form": no_banner_form,
                                      "is_authenticated": True,
                                      "is_admin": await is_admin(request),
                                      "short": True if short else False
                                  })

            except PinterestToken.DoesNotExist:
                return await auth_get_code(request)
        else:
            return HttpResponse('')


# Create your views here.
async def auth_get_code(request):
    if request.method == "POST":
        short = request.POST.get('short', None)

        scope = 'boards:read,boards:write,pins:read,pins:write'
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

        return render(request, "pinterest/pinterest_authenticate.html",
                      context={"auth_link": auth_link, "short": short})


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
            api_url = f'{settings.PINTEREST_API_URL}oauth/token'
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
            api_url = f'{settings.PINTEREST_API_URL}oauth/token'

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
                                     f'Click the button to remove connection, connect it once again. '
                                     f'{error_description}'}
    return {}


async def htmx_remove_pinterest(request):
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        current_bound_token = await PinterestToken.objects.aget(user_profile=user_profile)
        await current_bound_token.adelete()

        return render(request, "reload_profile.html")


async def get_boards(pinterest_token):
    response = await send_request({}, f'{settings.PINTEREST_API_URL}boards?privacy=PUBLIC', pinterest_token)
    try:
        boards = response['items']
        if not boards:
            default_board = await create_default_board(pinterest_token)
            if not 'id' in default_board:
                return {'error': 'Error creating default board.'}
            boards = [default_board]

        pinterest_token.boards = boards
        if not pinterest_token.chosen_board and boards:
            pinterest_token.chosen_board = boards[0]

        boards_ids = [board['id'] for board in boards]
        if pinterest_token.chosen_board['id'] not in boards_ids:
            print('chosen board not in boards, setting first board as chosen')
            pinterest_token.chosen_board = boards[0]

        await pinterest_token.asave()

        return {'boards': boards, 'chosen_board': pinterest_token.chosen_board}
    except KeyError:
        return {'error': f'Error getting pinterest boards. {response["message"]}'}


async def create_pin(pinterest_queue_element):
    user = pinterest_queue_element.user
    user_profile = await get_user_profile(user)
    pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)

    data = {
        "link": pinterest_queue_element.listing_link,
        "title": pinterest_queue_element.title,
        "description": pinterest_queue_element.description,
        "dominant_color": pinterest_queue_element.dominant_color,
        "board_id": pinterest_token.chosen_board['id'],
        "media_source":
            {
                "source_type": "image_url",
                "url": pinterest_queue_element.preview_image,
            },
    }
    response = await send_request(data, f'{settings.PINTEREST_API_URL}pins', pinterest_token, method='POST')

    return response


async def create_default_board(pinterest_token):
    data = {
        "name": "default",
        "privacy": "PUBLIC"
    }
    response = await send_request(data, f'{settings.PINTEREST_API_URL}boards', pinterest_token, method='POST')
    return response


async def htmx_select_board(request):
    if request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await PinterestToken.objects.aget(user_profile=user_profile)
        boards_form = await sync_to_async(PinterestBoardsForm)(request.POST, initial={
            'chosen': None, 'boards': token.boards
        })

        if boards_form.is_valid():
            board_id = boards_form.cleaned_data['board_title']
            token.chosen_board = [board for board in token.boards if board['id'] == board_id][0]
            await token.asave()
        else:
            print('select board form invalid')

        return render(request, 'pinterest/pinterest_board.html',
                      {'boards_form': boards_form})


async def htmx_no_banner(request):
    if request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await PinterestToken.objects.aget(user_profile=user_profile)
        no_banner_form = await sync_to_async(PinterestNoBannerForm)(request.POST, instance=token)

        if no_banner_form.is_valid():
            await sync_to_async(no_banner_form.save)()
        else:
            print('no banner form invalid')

        return render(request, 'pinterest/pinterest_no_banner.html',
                      {'no_banner_form': no_banner_form})


async def send_request(data, endpoint, token, method='GET', content_type='application/json'):
    headers = {
        'Content-Type': content_type,
        'Accept': 'application/json',
        'Authorization': f'Bearer {token.access_token}'
    }

    async with aiohttp.ClientSession() as session:
        if method == 'GET':
            async with session.get(endpoint, headers=headers) as resp:
                server_response = await resp.json()
                return server_response
        elif method == 'POST':
            async with session.post(endpoint, headers=headers, json=data) as resp:
                server_response = await resp.json()
                return server_response
