from parent.models import UUID
from asgiref.sync import sync_to_async


async def create_uuid_if_not_exists(uuid):
    try:
        filtered = await UUID.objects.aget(unique_id=uuid)
    except UUID.DoesNotExist:
        filtered = None

    try:
        if not filtered:
            print('Creating new UUID...')
            await UUID.objects.acreate(unique_id=uuid)
        else:
            print('UUID exists')
    except Exception as e:
        print(f'Error occurred while creating UUID: {e}')
