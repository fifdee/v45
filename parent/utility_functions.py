import gc
import os
import tempfile
import threading
import urllib
import uuid
from urllib import request
from urllib.request import urlopen

from asgiref.sync import sync_to_async
from django.conf import settings
from allauth.account.models import EmailAddress
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import InMemoryUploadedFile, TemporaryUploadedFile
from django.http import HttpResponse
from django.views.decorators.http import require_POST


def print_memory_allocation(place):
    ...
    # import tracemalloc
    # current, peak = tracemalloc.get_traced_memory()
    # current, peak = current / 10 ** 6, peak / 10 ** 6
    #
    # print('Current and peak memory usage - {}: {} {}'.format(place, current, peak))
    # snapshot = tracemalloc.take_snapshot()
    # top_stats = snapshot.statistics('lineno')
    # print("[ Top 5 ]")
    # for stat in top_stats[:5]:
    #     print(stat)


@sync_to_async
def set_session_item(request, key, value):
    request.session[key] = value


@sync_to_async
def get_session_item(request, key):
    return request.session.get(key)


async def verify_images(images, thumbnails):
    try:
        for image, thumbnail in zip(images, thumbnails):
            from parent.forms import ImageAsUrlCheck, ImageAsFileCheck
            form = ImageAsUrlCheck({'image': image, 'thumbnail': thumbnail})
            if not form.is_valid():
                form_file = ImageAsFileCheck({'image': image, 'thumbnail': thumbnail})
                if not form_file.is_valid():
                    return {'processing_error': 'Selected file is broken or not an image'}
    except Exception as e:
        print(e)
        return {'processing_error': str(e)[:100]}

    return {}


async def get_images_list_from_post_request(request, name='image'):
    images_list = []

    try:
        image = request.FILES[f'{name}']
        images_list.append(image)
    except Exception as e:
        ...

    try:
        image = request.POST[f'{name}']
        images_list.append(image)
    except Exception as e:
        ...

    for i in range(1, 50):
        try:
            image = request.FILES[f'{name}{i}']
            images_list.append(image)
        except Exception as e:
            ...

    for i in range(1, 50):
        image = None
        try:
            image = request.POST[f'{name}{i}']
            if image.startswith('http'):
                images_list.append(image)
            else:
                image = None

        except Exception as e:
            ...

        if not image:
            try:
                image = await get_session_item(request, f'{name}{i}')
                if image:
                    print(f'{name}{i} from session:', image)
                    images_list.append(image)
            except Exception as e:
                ...


    return images_list


async def get_model_class_fields_with_default_values(Model):
    fields = Model._meta.get_fields()
    fields_with_default_values = {}

    for field in fields:
        if field.has_default():
            default_value = Model._meta.get_field(field.name).get_default()
            fields_with_default_values[field.name] = default_value

    return fields_with_default_values


async def get_model_instance_fields_with_values(model_instance):
    fields = model_instance._meta.get_fields()
    fields_with_values = {}

    for field in fields:
        if not field.is_relation and not field.name == 'id':
            # if DecimalField, convert to string
            if field.get_internal_type() == 'DecimalField':
                fields_with_values[field.name] = str(getattr(model_instance, field.name))
            elif field.get_internal_type() == 'DateTimeField':
                fields_with_values[field.name] = getattr(model_instance, field.name).strftime('%Y-%m-%d %H:%M:%S')
            else:
                fields_with_values[field.name] = getattr(model_instance, field.name)

    return fields_with_values


async def time_to_log_in(uuid, app_cost):
    from parent.models import UUID
    if not uuid:
        return True

    try:
        uuid_model, created = await UUID.objects.aget_or_create(unique_id=uuid,
                                                                defaults={'unique_id': uuid})
    except UUID.DoesNotExist:
        return True

    if uuid_model.credits < app_cost:
        return True

    return False


@sync_to_async
@require_POST
def send_email_confirmation(request):
    if not request.user.is_authenticated:
        return HttpResponse('You need to be logged in', status=403)

    # Use the same flow as allauth's email management views to retain rate limits.
    from allauth.account.internal.flows.email_verification import (
        get_address_for_user,
        send_verification_email_to_address,
    )
    address = get_address_for_user(request.user)
    if address is None:
        return HttpResponse('No email address is available to confirm', status=400)
    if address.verified:
        return HttpResponse('Email address is already confirmed')
    if not send_verification_email_to_address(request, address):
        return HttpResponse('Please wait before requesting another confirmation email', status=429)

    return HttpResponse('Email confirmation sent')


@sync_to_async
def is_verified(user, is_authenticated):
    if is_authenticated:
        if EmailAddress.objects.filter(
                user=user, verified=True
        ).exists():
            return True
        else:
            return False
    else:
        return False


@sync_to_async
def write_file(file, destination) -> None:
    with open(destination, "wb+") as out:
        for chunk in file.chunks():
            out.write(chunk)


async def create_image_from_url_save_to_db_filenames(image_url, thumbnail_url, user, app_name, type='processed',
                                                     additional_json=None):
    from parent.models import UploadedImage
    await UploadedImage.objects.acreate(user=user, type=type, app_name=app_name,
                                        image_filename=get_filename_from_url(image_url),
                                        thumbnail_filename=get_filename_from_url(thumbnail_url),
                                        additional_json=additional_json)

    print('created image instance with filenames for user')


def create_image_from_url_save_to_db(image_url, thumbnail_url, user, app_name):
    print_memory_allocation('create_image_from_url_save_to_db begin')
    from django.core.files import File
    from django.db import close_old_connections

    to_upload = []

    for url in [image_url, thumbnail_url]:
        file_name = url.split('?')[0]
        file_name = file_name.split('/')[-1]
        print(file_name)

        to_upload.append(file_name)

    print_memory_allocation('create_image_from_url_save_to_db before creating image instance')
    from parent.models import UploadedImage
    img = UploadedImage.objects.create(user=user, type='processed', app_name=app_name)

    print_memory_allocation('create_image_from_url_save_to_db after creating image instance')

    def save_image():
        img_temp = request.urlretrieve(image_url)[0]
        img_temp2 = request.urlretrieve(thumbnail_url)[0]

        with open(img_temp, 'rb') as f:
            img.image.save(to_upload[0], File(f))

        with open(img_temp2, 'rb') as f:
            img.thumbnail.save(to_upload[1], File(f))

    save_image()

    print_memory_allocation('create_image_from_url_save_to_db after saving image instance')

    close_old_connections()
    gc.collect()

    print('created image instance for user')
    print_memory_allocation('create_image_from_url_save_to_db end')


def delete_queue_element_from_aws_paid_storage(queue_model):
    print('deleting queue element designs from aws paid storage', queue_model.designs_urls)

    designs_urls = queue_model.designs_urls
    bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME

    for design_url in designs_urls:
        try:
            settings.S3_CLIENT.delete_object(
                Bucket=bucket,
                Key=f'{queue_model.user.id}/{get_filename_from_url(design_url)}',
            )
        except Exception as e:
            print(e)


def delete_from_aws_paid_storage(file_model):
    bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME
    try:
        settings.S3_CLIENT.delete_object(
            Bucket=bucket,
            Key=f'{file_model.user.id}/{file_model.filename}',
        )
    except Exception as e:
        print(e)


def delete_from_aws(image_model):
    bucket = settings.AWS_STORAGE_BUCKET_NAME

    if image_model.image and image_model.thumbnail:
        try:
            for image in [image_model.image, image_model.thumbnail]:
                settings.S3_CLIENT.delete_object(
                    Bucket=bucket,
                    Key=f'media/{image.name}',
                )
        except Exception as e:
            print(e)

    else:
        try:
            for image_filename in [image_model.image_filename, image_model.thumbnail_filename]:
                settings.S3_CLIENT.delete_object(
                    Bucket=bucket,
                    Key=f'media/{image_filename}',
                )
            if image_model.additional_json:
                try:
                    psd_filename = image_model.additional_json['psd']
                    settings.S3_CLIENT.delete_object(
                        Bucket=bucket,
                        Key=f'media/{psd_filename}',
                    )

                    default_jpg_filename = psd_filename + 'default.jpg'
                    settings.S3_CLIENT.delete_object(
                        Bucket=bucket,
                        Key=f'media/{default_jpg_filename}',
                    )
                except Exception as e:
                    print(e)
        except Exception as e:
            print(e)


def get_filename_from_url(url):
    from urllib.parse import urlparse
    import os

    a = urlparse(url)
    return os.path.basename(a.path)


@sync_to_async
def encode_to_base64(image):
    import base64
    import six

    chunk_size = 8192  # You can adjust the chunk size as needed

    if isinstance(image, InMemoryUploadedFile):
        encoded_chunks = []
        for chunk in image.chunks(chunk_size):
            encoded_chunk = base64.b64encode(chunk)
            encoded_chunks.append(encoded_chunk)

    else:
        with open(image.temporary_file_path(), "rb") as image_file:
            encoded_chunks = []
            while True:
                chunk = image_file.read(chunk_size)
                if not chunk:
                    break
                encoded_chunk = base64.b64encode(chunk)
                encoded_chunks.append(encoded_chunk)

    encoded_string = six.text_type(b''.join(encoded_chunks), encoding='utf-8')

    print('encoded string: ', encoded_string[:50])

    return encoded_string


@sync_to_async
def decode_base64_file(data):
    def get_file_extension(file_name, decoded_file):
        import imghdr

        extension = imghdr.what(file_name, decoded_file)
        extension = "jpg" if extension == "jpeg" else extension

        return extension

    from django.core.files.base import ContentFile
    import base64
    import six
    import uuid

    # Check if this is a base64 string
    if isinstance(data, six.string_types):
        # Check if the base64 string is in the "data:" format
        if 'data:' in data and ';base64,' in data:
            # Break out the header from the base64 content
            header, data = data.split(';base64,')

        # Try to decode the file. Return validation error if it fails.
        try:
            decoded_file = base64.b64decode(data)
        except TypeError:
            TypeError('invalid_image')

        # Generate file name:
        file_name = str(uuid.uuid4())[:12]  # 12 characters are more than enough.
        # Get the file name extension:
        file_extension = get_file_extension(file_name, decoded_file)

        complete_file_name = "%s.%s" % (file_name, file_extension,)

        return ContentFile(decoded_file, name=complete_file_name)


async def base64_image_verified(base64_image):
    from PIL import Image
    from io import BytesIO
    import base64

    try:
        input_image = base64_image
        img_data = input_image.split(',')[1]
        img_decoded = base64.b64decode(img_data)
        img = Image.open(BytesIO(img_decoded))
        img.verify()
        img.close()
    except Exception as e:
        print(e)
        return False

    return True


def get_bucket_and_key_from_url(s3_url):
    from urllib.parse import urlparse, unquote
    # Parse the URL
    parsed_url = urlparse(s3_url)

    # Extract the bucket name from the host (e.g., 'image-processing-stuff.s3.amazonaws.com')
    bucket_name = parsed_url.netloc.split('.')[0]

    # Extract the object key and decode any URL-encoded characters
    object_key = unquote(parsed_url.path.lstrip('/'))

    return bucket_name, object_key


async def get_file_size_from_url(s3_url):
    from aiobotocore.session import get_session
    # Create an async session
    session = get_session()

    try:
        # Extract bucket name and object key from the URL
        bucket_name, object_key = get_bucket_and_key_from_url(s3_url)

        # Create an S3 client using your AWS credentials
        async with session.create_client(
                's3',
                region_name=settings.AWS_REGION_NAME,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID
        ) as s3_client:
            # Fetch the object's metadata
            response = await s3_client.head_object(Bucket=bucket_name, Key=object_key)

            # Get the size of the object in bytes
            file_size = response['ContentLength']
            file_size = file_size / 1024 / 1024
            print(f"File size: {file_size} MB")
            return file_size
    except Exception as e:
        return None
