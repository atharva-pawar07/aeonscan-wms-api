from django.db import models
from django.db.models import Q


class Location(models.Model):

    class LocationType(models.TextChoices):
        TRANSFER = "TRANSFER", "Transfer Point"
        STORAGE = "STORAGE", "Storage"

    code = models.CharField(max_length=5, unique=True)
    row = models.PositiveSmallIntegerField()
    column = models.PositiveSmallIntegerField()
    location_type = models.CharField(
        max_length=10,
        choices=LocationType.choices,
    )

    class Meta:
        ordering = ["row", "column"]
        constraints = [
            models.UniqueConstraint(
                fields=["row", "column"],
                name="unique_warehouse_grid_position",
            ),
            models.CheckConstraint(
                condition=Q(row__gte=1) & Q(row__lte=5),
                name="location_row_between_1_and_5",
            ),
            models.CheckConstraint(
                condition=Q(column__gte=1) & Q(column__lte=5),
                name="location_column_between_1_and_5",
            ),
        ]

    def __str__(self):
        return self.code


class Pallet(models.Model):

    class Status(models.TextChoices):
        STORED = "STORED", "Stored"
        IN_TRANSIT = "IN_TRANSIT", "In Transit"
        UNLOADED = "UNLOADED", "Unloaded"

    pallet_number = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    current_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="pallets",
        null=True,
        blank=True,
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.UNLOADED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["current_location"],
                condition=Q(status="STORED"),
                name="one_stored_pallet_per_location",
            ),
            models.CheckConstraint(
                condition=(
                    ~Q(status="STORED")
                    | Q(current_location__isnull=False)
                ),
                name="stored_pallet_requires_location",
            ),
        ]

    def __str__(self):
        return self.pallet_number


class Shuttle(models.Model):

    class Status(models.TextChoices):
        IDLE = "IDLE", "Idle"
        MOVING = "MOVING", "Moving"
        CHARGING = "CHARGING", "Charging"
        MAINTENANCE = "MAINTENANCE", "Maintenance"

    shuttle_id = models.CharField(max_length=50, unique=True)
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.IDLE,
    )
    battery_level = models.PositiveSmallIntegerField(default=100)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(battery_level__gte=0)
                & Q(battery_level__lte=100),
                name="shuttle_battery_between_0_and_100",
            ),
        ]

    def __str__(self):
        return self.shuttle_id


class PalletMovement(models.Model):

    class MovementType(models.TextChoices):
        LOADED = "LOADED", "Loaded"
        UNLOADED = "UNLOADED", "Unloaded"

    pallet = models.ForeignKey(
        Pallet,
        on_delete=models.PROTECT,
        related_name="movements",
    )
    movement_type = models.CharField(
        max_length=10,
        choices=MovementType.choices,
    )
    source_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="outgoing_movements",
        null=True,
        blank=True,
    )
    destination_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="incoming_movements",
        null=True,
        blank=True,
    )
    performed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="pallet_movements",
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.pallet.pallet_number} - {self.movement_type}"
