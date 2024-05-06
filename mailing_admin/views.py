from asgiref.sync import sync_to_async
from django.core.mail import send_mail
from django.http import HttpResponse
from django.shortcuts import render, redirect

from mailing_admin.forms import EmailMailingForm
from mailing_admin.models import EmailMailing
from parent.views import is_admin


# Create your views here.
async def show(request):
    if not await is_admin(request):
        return HttpResponse('Forbidden')

    if request.method == 'GET':
        context = {}

        last_email = await sync_to_async(EmailMailing.objects.last)()
        if last_email:
            form = EmailMailingForm(initial={'email_from': last_email.email_from, 'email_to': '',
                                             'subject': last_email.subject, 'message': last_email.message})
        else:
            form = EmailMailingForm()
        context['form'] = form

        return render(request, 'mailing_admin/show.html', context)


async def send(request):
    if not await is_admin(request):
        return HttpResponse('Forbidden')

    if request.method == 'POST':
        context = {}
        form = EmailMailingForm(request.POST)
        if form.is_valid():
            email_from = form.cleaned_data['email_from']
            email_to = form.cleaned_data['email_to']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            await EmailMailing.objects.acreate(user=request.user, email_from=email_from, email_to=email_to,
                                               subject=subject, message=message)

            last_email = await sync_to_async(EmailMailing.objects.last)()
            if last_email:
                form = EmailMailingForm(initial={'email_from': last_email.email_from, 'email_to': '',
                                                 'subject': last_email.subject, 'message': last_email.message})
            else:
                form = EmailMailingForm()

            try:
                await sync_to_async(send_mail)(subject=subject, message=message, from_email=email_from,
                                               recipient_list=[email_to])
            except Exception as e:
                form.add_error(None, f'Error: {e}')

            context['form'] = form

            return render(request, 'mailing_admin/show.html', context)
        else:
            context['form'] = form
            return render(request, 'mailing_admin/show.html', context)
