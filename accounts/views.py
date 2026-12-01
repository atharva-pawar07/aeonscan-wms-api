
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.views import TokenObtainPairView

from .models import User
from .permissions import IsAdmin
from .serializers import (
    AdminManagedUserSerializer,
    AdminPasswordResetSerializer,
    AdminUserCreateSerializer,
    CustomTokenObtainPairSerializer,
    UserProfileSerializer,
)


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class CurrentUserView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user


class AdminUserListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return User.objects.filter(
            is_superuser=False
        ).order_by("username")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminUserCreateSerializer

        return AdminManagedUserSerializer


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminManagedUserSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        return User.objects.filter(is_superuser=False)

    def update(self, request, *args, **kwargs):
        if str(kwargs["pk"]) == str(request.user.pk):
            return Response(
                {"detail": "You cannot modify your own account here."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().update(request, *args, **kwargs)


class AdminUserPasswordResetView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        user = get_object_or_404(
            User.objects.filter(is_superuser=False),
            pk=pk,
        )

        serializer = AdminPasswordResetSerializer(
            data=request.data,
            context={"user": user},
        )
        serializer.is_valid(raise_exception=True)

        user.set_password(serializer.validated_data["password"])
        user.save(update_fields=["password"])

        return Response(
            {"detail": "Password reset successfully."},
            status=status.HTTP_200_OK,
        )


class AdminUserDeactivateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        if str(pk) == str(request.user.pk):
            return Response(
                {"detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = get_object_or_404(
            User.objects.filter(is_superuser=False),
            pk=pk,
        )

        if not user.is_active:
            return Response(
                {"detail": "This account is already inactive."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.is_active = False
        user.save(update_fields=["is_active"])

        return Response(
            {"detail": "User access deactivated successfully."},
            status=status.HTTP_200_OK,
        )
