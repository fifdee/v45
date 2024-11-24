from django.core.management.base import BaseCommand
from etsy_uploader.models import EtsyPreset


class Command(BaseCommand):
    help = 'Updates all EtsyPreset instances to set crop field to False'

    def handle(self, *args, **options):
        # Get count before update
        total_presets = EtsyPreset.objects.count()

        # Perform the update
        updated_count = EtsyPreset.objects.update(crop=False)

        # Print results
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully updated {updated_count} out of {total_presets} EtsyPreset instances. '
                f'Set crop=False for all records.'
            )
        )