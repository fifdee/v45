from django.http import HttpResponse
from django.shortcuts import render


# Create your views here.
async def home(request):
    return render(request, 'background_remover/background_remover.html', {})