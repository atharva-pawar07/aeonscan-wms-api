from django.urls import path

from .views import (
    LoadPalletView,
    ShuttleListView,
    UnloadPalletView,
    WarehouseLocationListView,
)

urlpatterns = [
    path(
        "locations/",
        WarehouseLocationListView.as_view(),
        name="warehouse-locations",
    ),
    path(
        "shuttles/",
        ShuttleListView.as_view(),
        name="shuttle-list",
    ),
    path(
        "load/",
        LoadPalletView.as_view(),
        name="load-pallet",
    ),
    path(
        "unload/",
        UnloadPalletView.as_view(),
        name="unload-pallet",
    ),
]
