import os
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from dashboard.models import DailyWarehouseSnapshot
from warehouse.models import Location, Pallet, Shuttle


class Command(BaseCommand):
    help = "Create repeatable evaluation accounts and warehouse demo data"

    ACCOUNT_CONFIG = (
        ("ADMIN", "EVAL_ADMIN_USERNAME", "EVAL_ADMIN_PASSWORD"),
        ("AUDITOR", "EVAL_AUDITOR_USERNAME", "EVAL_AUDITOR_PASSWORD"),
        ("TECHNICIAN", "EVAL_TECHNICIAN_USERNAME", "EVAL_TECHNICIAN_PASSWORD"),
    )

    def get_credentials(self):
        credentials = []

        for role, username_var, password_var in self.ACCOUNT_CONFIG:
            username = os.environ.get(username_var, "").strip()
            password = os.environ.get(password_var, "")

            if not username or not password:
                raise CommandError(
                    f"Both {username_var} and {password_var} must be set."
                )

            if not 12 <= len(password) <= 128:
                raise CommandError(
                    f"{password_var} must contain 12-128 characters."
                )

            if any(character.isspace() for character in password):
                raise CommandError(
                    f"{password_var} must not contain whitespace."
                )

            credentials.append((role, username, password))

        usernames = [item[1] for item in credentials]

        if len(set(usernames)) != len(usernames):
            raise CommandError(
                "Each evaluation account must have a unique username."
            )

        return credentials

    @transaction.atomic
    def handle(self, *args, **options):
        credentials = self.get_credentials()

        # Create the 5x5 warehouse layout.
        for row_index, row_letter in enumerate("ABCDE", start=1):
            for column in range(1, 6):
                code = f"{row_letter}{column}"

                location_type = (
                    Location.LocationType.TRANSFER
                    if code == "A1"
                    else Location.LocationType.STORAGE
                )

                location, created = Location.objects.get_or_create(
                    code=code,
                    defaults={
                        "row": row_index,
                        "column": column,
                        "location_type": location_type,
                    },
                )

                if (
                    location.row != row_index
                    or location.column != column
                    or location.location_type != location_type
                ):
                    raise CommandError(
                        f"Existing location {code} has an unexpected "
                        "configuration."
                    )

        # Create demo accounts without modifying existing accounts.
        for role, username, password in credentials:
            user = User.objects.filter(username=username).first()

            if user:
                if user.role != role:
                    raise CommandError(
                        f"Username '{username}' already exists with a "
                        "different role. Choose another username."
                    )
                continue

            user = User(
                username=username,
                role=role,
                is_staff=role == "ADMIN",
                is_superuser=role == "ADMIN",
            )
            user.set_password(password)
            user.save()

        # Create the shuttle if it does not exist.
        Shuttle.objects.get_or_create(
            shuttle_id="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_level": 100,
            },
        )

        # Add demo pallets only to available storage locations.
        demo_locations = [
            "B1", "B2", "B3", "B4",
            "C1", "C2", "C3", "C4",
        ]

        for index, code in enumerate(demo_locations, start=1):
            location = Location.objects.get(code=code)
            pallet_number = f"DEMO-PALLET-{index:03d}"
            barcode = f"DEMO-BARCODE-{index:03d}"

            if Pallet.objects.filter(pallet_number=pallet_number).exists():
                continue

            if Pallet.objects.filter(barcode=barcode).exists():
                continue

            if Pallet.objects.filter(
                current_location=location,
                status=Pallet.Status.STORED,
            ).exists():
                continue

            Pallet.objects.create(
                pallet_number=pallet_number,
                barcode=barcode,
                product_name=f"Demo Product {index}",
                quantity=index * 10,
                current_location=location,
                status=Pallet.Status.STORED,
            )

        # Create illustrative seven-day sample history.
        today = timezone.localdate()

        current_occupied = Pallet.objects.filter(
            status=Pallet.Status.STORED,
            current_location__location_type=Location.LocationType.STORAGE,
        ).count()

        if current_occupied > 24:
            raise CommandError(
                "Stored pallet count exceeds warehouse capacity."
            )

        sample_occupancy = [4, 5, 5, 6, 7, 7, current_occupied]

        for days_ago, occupied in enumerate(reversed(sample_occupancy)):
            snapshot_date = today - timedelta(days=days_ago)

            DailyWarehouseSnapshot.objects.get_or_create(
                snapshot_date=snapshot_date,
                defaults={
                    "occupied_locations": occupied,
                    "free_locations": 24 - occupied,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Evaluation setup completed successfully."
            )
        )

        self.stdout.write(
            f"Users: {User.objects.count()} | "
            f"Locations: {Location.objects.count()} | "
            f"Pallets: {Pallet.objects.count()} | "
            f"Shuttles: {Shuttle.objects.count()} | "
            f"Snapshots: {DailyWarehouseSnapshot.objects.count()}"
        )
