from rest_framework import serializers


class LoadPalletSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=50)
    barcode = serializers.CharField(max_length=100)
    product_name = serializers.CharField(max_length=200)
    quantity = serializers.IntegerField(min_value=1)
    destination_location = serializers.CharField(max_length=5)


class UnloadPalletSerializer(serializers.Serializer):
    location_code = serializers.CharField(max_length=5)
