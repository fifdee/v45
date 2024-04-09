import threading

from asgiref.sync import sync_to_async
from django.conf import settings
from allauth.account.models import EmailAddress
from django.http import HttpResponse


async def verify_images(images, thumbnails):
    images_to_verify = []
    thumbnails_to_verify = []

    try:
        for image, thumbnail in zip(images, thumbnails):
            from parent.forms import ImageAsUrlCheck
            form = ImageAsUrlCheck({'image': image, 'thumbnail': thumbnail})
            if not form.is_valid():
                images_to_verify.append(image)
                thumbnails_to_verify.append(thumbnail)
    except Exception as e:
        print(e)
        return {'processing_error': str(e)[:100]}

    for image in images_to_verify:
        if not await base64_image_verified(image):
            return {'processing_error': 'Selected file is broken or not an image'}

    for thumbnail in thumbnails_to_verify:
        if not await base64_image_verified(thumbnail):
            return {'processing_error': 'Selected file is broken or not an image'}

    return {}


async def get_images_list_from_post_request(request, name='image'):
    images_list = []

    try:
        image = request.POST[f'{name}']
        images_list.append(image)
    except Exception as e:
        ...

    for i in range(1, 300):
        try:
            image = request.POST[f'{name}{i}']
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
def send_email_confirmation(request):
    from allauth.account.utils import send_email_confirmation
    send_email_confirmation(request, request.user)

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


def create_image_from_url_save_to_db(url, thumbnail, user, app_name):
    from PIL import Image
    import requests
    from io import BytesIO

    response = requests.get(url)

    try:
        img = Image.open(BytesIO(response.content))
        img.verify()
        print('image verified')
    except Exception as e:
        print(e)

    def get_file_extension(file_name, decoded_file):
        import imghdr

        extension = imghdr.what(file_name, decoded_file)
        extension = "jpg" if extension == "jpeg" else extension

        return extension

    import uuid
    file_name = str(uuid.uuid4())[:12]
    file_extension = get_file_extension(file_name, response.content)

    complete_file_name = "%s.%s" % (file_name, file_extension,)

    from django.core.files.base import ContentFile
    file = ContentFile(response.content, name=complete_file_name)

    from parent.models import UploadedImage
    UploadedImage.objects.create(user=user, image=file, thumbnail=thumbnail, type='processed', app_name=app_name)

    print('created image instance for user')


def delete_from_aws(image_model):
    bucket = settings.AWS_STORAGE_BUCKET_NAME

    try:
        for image in [image_model.image, image_model.thumbnail]:
            settings.S3_CLIENT.delete_object(
                Bucket=bucket,
                Key=f'media/{image.name}',
            )
    except Exception as e:
        print(e)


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
