
from django.core.management.base import BaseCommand

from warehouse.models import Location


class Command(BaseCommand):
    help = "Create the initial 5x5 warehouse layout"

    def handle(self, *args, **options):
        rows = "ABCDE"
        created_count = 0

        for row_index, row_letter in enumerate(rows, start=1):
            for column in range(1, 6):
                code = f"{row_letter}{column}"

                location_type = (
                    Location.LocationType.TRANSFER
                    if code == "A1"
                    else Location.LocationType.STORAGE
                )

                _, created = Location.objects.get_or_create(
                    code=code,
                    defaults={
                        "row": row_index,
                        "column": column,
                        "location_type": location_type,
                    },
                )

                if created:
                    created_count += 1

        total = Location.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Warehouse setup complete. "
                f"{created_count} locations created; "
                f"{total} locations currently exist."
            )
        )
