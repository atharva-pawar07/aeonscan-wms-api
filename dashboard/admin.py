from django.contrib import admin

from .models import DailyWarehouseSnapshot


@admin.register(DailyWarehouseSnapshot)
class DailyWarehouseSnapshotAdmin(admin.ModelAdmin):
    list_display = (
        "snapshot_date",
        "occupied_locations",
        "free_locations",
    )
    ordering = ("-snapshot_date",)
    list_per_page = 20
