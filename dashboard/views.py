from django.utils import timezone
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from warehouse.models import Location, Pallet
from .models import DailyWarehouseSnapshot


class IsAdminOrAuditor(BasePermission):
    message = "Only administrators and auditors can access this dashboard."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ("ADMIN", "AUDITOR")
        )


class AuditorDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAuditor]

    def get(self, request):
        today = timezone.localdate()

        total_capacity = Location.objects.filter(
            location_type=Location.LocationType.STORAGE
        ).count()

        occupied = Pallet.objects.filter(
            status=Pallet.Status.STORED,
            current_location__location_type=Location.LocationType.STORAGE,
        ).count()

        free = total_capacity - occupied

        occupancy_percentage = (
            round((occupied / total_capacity) * 100, 2)
            if total_capacity
            else 0
        )

        snapshots = DailyWarehouseSnapshot.objects.filter(
            snapshot_date__gte=today - timezone.timedelta(days=6),
            snapshot_date__lte=today,
        ).order_by("snapshot_date")

        history = [
            {
                "date": snapshot.snapshot_date.isoformat(),
                "occupied": snapshot.occupied_locations,
                "free": snapshot.free_locations,
            }
            for snapshot in snapshots
        ]

        return Response({
            "current": {
                "total_capacity": total_capacity,
                "occupied": occupied,
                "free": free,
                "occupancy_percentage": occupancy_percentage,
            },
            "history": history,
            "history_note": (
                "Historical values are illustrative sample snapshots "
                "created by the evaluation setup command. They are not "
                "historical sensor measurements."
            ),
        })
