from django.db import transaction

from parent.models import UUID
from asgiref.sync import sync_to_async


@sync_to_async
def create_uuid_if_not_exists(uuid):
    with transaction.atomic():
        try:
            filtered = UUID.objects.aget(unique_id=uuid)
        except UUID.DoesNotExist:
            filtered = None

        if not filtered:
            print('Creating new UUID...')
            UUID.objects.create(unique_id=uuid)
        else:
            print('UUID exists')
