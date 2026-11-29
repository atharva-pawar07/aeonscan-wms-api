from rest_framework import serializers

from .models import Location, Pallet, Shuttle


class PalletSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Pallet
        fields = (
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "status",
        )


class LocationSerializer(serializers.ModelSerializer):
    occupancy = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = (
            "id",
            "code",
            "row",
            "column",
            "location_type",
            "occupancy",
            "pallet",
        )

    def get_stored_pallet(self, obj):
        return next(
            (
                item
                for item in obj.pallets.all()
                if item.status == Pallet.Status.STORED
            ),
            None,
        )

    def get_pallet(self, obj):
        pallet = self.get_stored_pallet(obj)

        if pallet is None:
            return None

        return PalletSummarySerializer(pallet).data

    def get_occupancy(self, obj):
        if obj.location_type == Location.LocationType.TRANSFER:
            return "TRANSFER"

        return (
            "OCCUPIED"
            if self.get_stored_pallet(obj) is not None
            else "FREE"
        )


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = (
            "id",
            "shuttle_id",
            "status",
            "battery_level",
        )
