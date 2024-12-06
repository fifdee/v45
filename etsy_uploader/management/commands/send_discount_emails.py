from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.utils import timezone
import logging
import time

logger = logging.getLogger(__name__)

DISCOUNT_LINK = 'https://toolsforsellers.etsy.com?coupon=CYBERBLACK'
VALID_UNTIL = '3rd December, 2024'


class Command(BaseCommand):
    help = 'Sends discount links to all users with verified email addresses'

    def add_arguments(self, parser):
        parser.add_argument(
            '--batch-size',
            type=int,
            default=20,
            help='Number of emails to send in each batch'
        )
        parser.add_argument(
            '--delay',
            type=float,
            default=1.0,
            help='Delay in seconds between batches'
        )

    def handle(self, *args, **options):
        User = get_user_model()
        batch_size = options['batch_size']
        delay = options['delay']

        # Get all users with verified email addresses
        verified_users = User.objects.filter(
            is_active=True,
            email__isnull=False
        ).exclude(email='')

        total_users = verified_users.count()
        successful_sends = 0
        failed_sends = 0

        self.stdout.write(f"Found {total_users} users with verified emails")

        # Process users in batches
        for i in range(0, total_users, batch_size):
            batch_users = verified_users[i:i + batch_size]

            for user in batch_users:
                try:
                    discount_link = DISCOUNT_LINK

                    # Prepare email content
                    context = {
                        'user': user,
                        'discount_link': discount_link,
                        'valid_until': VALID_UNTIL,
                    }

                    # Render email content from template
                    email_content = render_to_string('emails/discount_offer.txt', context)

                    send_mail(
                        subject='Discount: 30% off on all credits packs | v45.org',
                        message=email_content,
                        from_email="support@v45.org",
                        recipient_list=[user.email],
                        fail_silently=False
                    )

                    successful_sends += 1
                    self.stdout.write(f"Successfully sent email to {user.email}")

                except Exception as e:
                    failed_sends += 1
                    logger.error(f"Failed to send email to {user.email}: {str(e)}")
                    self.stdout.write(self.style.ERROR(f"Failed to send email to {user.email}: {str(e)}"))

            # Add delay between batches to prevent overwhelming email server
            if i + batch_size < total_users:
                time.sleep(delay)

        # Print summary
        self.stdout.write(self.style.SUCCESS(
            f"\nEmail campaign completed:\n"
            f"Total users: {total_users}\n"
            f"Successful sends: {successful_sends}\n"
            f"Failed sends: {failed_sends}"
        ))