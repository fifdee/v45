from asgiref.sync import sync_to_async
from django.shortcuts import render


@sync_to_async
def is_authenticated(request):
    if request.user.is_authenticated:
        return True
    else:
        return False


async def home(request):
    return render(request, 'background_remover/background_remover.html',
                  {'is_authenticated': await is_authenticated(request)})
