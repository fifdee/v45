from asgiref.sync import sync_to_async
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render

from etsy_uploader.models import PaidStorageFile
from parent.views import is_authenticated


async def htmx_show_paid_storage_files(request, index):
    if request.method == 'POST':
        print(f'htmx_show_paid_storage_files')
        try:
            paid_storage_files = await get_x_paid_storage_files(request, index)

            context = {
                'paid_storage_files': paid_storage_files,
                f'paid_storage_files_index': int(index) + len(paid_storage_files),
            }

            for key, value in request.POST.items():
                print(f'{key}: {value}')
                if key == 'is_authenticated' and value == 'true':
                    context['is_authenticated'] = True
                elif key == 'is_admin' and value == 'true':
                    context['is_admin'] = True
                else:
                    context[key] = value

            return render(request, f'etsy_uploader/10_paid_storage_files.html',
                          context=context)
        except Exception as e:
            print(e)
            return HttpResponse('No more images')


@sync_to_async
def get_x_paid_storage_files(request, index):
    files = PaidStorageFile.objects.filter(user=request.user).order_by('-created_at')[int(index):int(index) + 10]

    output = []
    for file in files:
        output.append(
            {'archive_url': f'https://zmcni21hb87al9239jan.s3.amazonaws.com/{request.user.id}/{file.filename}',
             'size_in_mega_bytes': file.size_in_mega_bytes,
             'created_at': file.created_at,
             'archive_password': file.archive_password,
             'listing_url': file.listing_url,
             'id': file.id
             })

    return output


async def delete_file(request, id):
    if request.method == 'POST':
        try:
            file = await PaidStorageFile.objects.aget(id=id, user=request.user)
            await file.adelete()
            return HttpResponse('File deleted')
        except Exception as e:
            print(e)
            return HttpResponse('File not found')


async def get_paid_storage_info(request):
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        paid_storage_objects = PaidStorageFile.objects.filter(user=request.user)
        number_of_files = await paid_storage_objects.acount()
        if number_of_files == 0:
            return HttpResponse(
                f"Number of files: 0, Total size: 0 MB, Cost per day: 0 credits.")

        total_size = await sync_to_async(paid_storage_objects.aggregate)(size_in_mega_bytes=Sum('size_in_mega_bytes'))
        print(total_size)
        cost_per_day = int(total_size['size_in_mega_bytes'] * 2 / 1000)

        return HttpResponse(
            f"Number of files: {number_of_files}, total size: {total_size['size_in_mega_bytes']} MB, cost per day: {cost_per_day} credits.")
