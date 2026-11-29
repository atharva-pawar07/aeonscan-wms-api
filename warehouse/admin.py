
from django.contrib import admin

from .models import Location, Pallet, PalletMovement, Shuttle


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("code", "row", "column", "location_type")
    list_filter = ("location_type",)
    search_fields = ("code",)
    ordering = ("row", "column")


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = (
        "pallet_number",
        "barcode",
        "product_name",
        "quantity",
        "current_location",
        "status",
    )
    list_filter = ("status",)
    search_fields = ("pallet_number", "barcode", "product_name")


@admin.register(Shuttle)
class ShuttleAdmin(admin.ModelAdmin):
    list_display = ("shuttle_id", "status", "battery_level")
    list_filter = ("status",)
    search_fields = ("shuttle_id",)


@admin.register(PalletMovement)
class PalletMovementAdmin(admin.ModelAdmin):
    list_display = (
        "pallet",
        "movement_type",
        "source_location",
        "destination_location",
        "performed_by",
        "timestamp",
    )
    list_filter = ("movement_type", "timestamp")
    search_fields = ("pallet__pallet_number", "performed_by__username")
    readonly_fields = (
        "pallet",
        "movement_type",
        "source_location",
        "destination_location",
        "performed_by",
        "timestamp",
    )
