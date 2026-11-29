from django.db import IntegrityError, transaction
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import CanOperateWarehouse
from .models import Location, Pallet, PalletMovement, Shuttle
from .operation_serializers import (
    LoadPalletSerializer,
    UnloadPalletSerializer,
)
from .serializers import (
    LocationSerializer,
    PalletSummarySerializer,
    ShuttleSerializer,
)


class WarehouseLocationListView(ListAPIView):
    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Location.objects.prefetch_related("pallets").all()


class ShuttleListView(ListAPIView):
    serializer_class = ShuttleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Shuttle.objects.all()


class LoadPalletView(APIView):
    permission_classes = [IsAuthenticated, CanOperateWarehouse]

    def post(self, request):
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            with transaction.atomic():
                try:
                    destination = Location.objects.select_for_update().get(
                        code=data["destination_location"]
                    )
                except Location.DoesNotExist:
                    raise ValidationError({
                        "destination_location": "The specified location does not exist."
                    })

                if destination.location_type != Location.LocationType.STORAGE:
                    raise ValidationError({
                        "destination_location": "Pallets can only be loaded into storage locations."
                    })

                occupied = Pallet.objects.filter(
                    current_location=destination,
                    status=Pallet.Status.STORED,
                ).exists()

                if occupied:
                    raise ValidationError({
                        "destination_location": "This location is already occupied."
                    })

                if Pallet.objects.filter(
                    pallet_number=data["pallet_number"]
                ).exists():
                    raise ValidationError({
                        "pallet_number": "This pallet number already exists."
                    })

                if Pallet.objects.filter(
                    barcode=data["barcode"]
                ).exists():
                    raise ValidationError({
                        "barcode": "This barcode already exists."
                    })

                transfer_point = Location.objects.filter(
                    location_type=Location.LocationType.TRANSFER
                ).first()

                if transfer_point is None:
                    raise ValidationError(
                        "The warehouse transfer point is not configured."
                    )

                pallet = Pallet.objects.create(
                    pallet_number=data["pallet_number"],
                    barcode=data["barcode"],
                    product_name=data["product_name"],
                    quantity=data["quantity"],
                    current_location=destination,
                    status=Pallet.Status.STORED,
                )

                PalletMovement.objects.create(
                    pallet=pallet,
                    movement_type=PalletMovement.MovementType.LOADED,
                    source_location=transfer_point,
                    destination_location=destination,
                    performed_by=request.user,
                )

        except IntegrityError:
            raise ValidationError(
                "The pallet could not be loaded because of a data conflict. Refresh the warehouse and try again."
            )

        return Response(
            {
                "message": "Pallet loaded successfully.",
                "pallet": PalletSummarySerializer(pallet).data,
                "location": destination.code,
            },
            status=status.HTTP_201_CREATED,
        )


class UnloadPalletView(APIView):
    permission_classes = [IsAuthenticated, CanOperateWarehouse]

    def post(self, request):
        serializer = UnloadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        location_code = serializer.validated_data["location_code"]

        with transaction.atomic():
            try:
                location = Location.objects.select_for_update().get(
                    code=location_code
                )
            except Location.DoesNotExist:
                raise ValidationError({
                    "location_code": "The specified location does not exist."
                })

            if location.location_type != Location.LocationType.STORAGE:
                raise ValidationError({
                    "location_code": "Only storage locations can be unloaded."
                })

            pallet = (
                Pallet.objects.select_for_update()
                .filter(
                    current_location=location,
                    status=Pallet.Status.STORED,
                )
                .first()
            )

            if pallet is None:
                raise ValidationError({
                    "location_code": "This location does not contain a stored pallet."
                })

            transfer_point = Location.objects.filter(
                location_type=Location.LocationType.TRANSFER
            ).first()

            if transfer_point is None:
                raise ValidationError(
                    "The warehouse transfer point is not configured."
                )

            PalletMovement.objects.create(
                pallet=pallet,
                movement_type=PalletMovement.MovementType.UNLOADED,
                source_location=location,
                destination_location=transfer_point,
                performed_by=request.user,
            )

            pallet.status = Pallet.Status.UNLOADED
            pallet.current_location = None
            pallet.save(
                update_fields=["status", "current_location", "updated_at"]
            )

        return Response(
            {
                "message": "Pallet unloaded successfully.",
                "pallet": PalletSummarySerializer(pallet).data,
                "source_location": location.code,
                "destination_location": transfer_point.code,
            },
            status=status.HTTP_200_OK,
        )
