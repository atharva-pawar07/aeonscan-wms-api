from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    message = "Administrator access is required."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "ADMIN"
        )


class CanOperateWarehouse(BasePermission):
    message = "Only administrators and technicians can perform this operation."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ("ADMIN", "TECHNICIAN")
        )
