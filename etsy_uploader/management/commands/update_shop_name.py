from django.core.management.base import BaseCommand
from parent.models import User
from etsy_uploader.models import BulkUploadQueueElement


class Command(BaseCommand):
    help = 'Update shop_name for BulkUploadQueueElement based on username'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username of the user')
        parser.add_argument('shop_name', type=str, help='New shop name to set')

    def handle(self, *args, **kwargs):
        username = kwargs['username']
        shop_name = kwargs['shop_name']

        try:
            # Fetch the user by username
            user = User.objects.get(username=username)
            # Update the shop_name for all queue elements for this user
            updated_count = BulkUploadQueueElement.objects.filter(user=user).update(shop_name=shop_name)
            self.stdout.write(self.style.SUCCESS(f'Successfully updated {updated_count} elements for user {username}.'))
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User with username {username} does not exist.'))
