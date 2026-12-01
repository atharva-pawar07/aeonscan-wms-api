
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AdminUserDeactivateView,
    AdminUserDetailView,
    AdminUserListCreateView,
    AdminUserPasswordResetView,
    CurrentUserView,
    LoginView,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="token_obtain_pair"),
    path("refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("me/", CurrentUserView.as_view(), name="current_user"),

    path("users/", AdminUserListCreateView.as_view(), name="admin_user_list_create"),
    path("users/<int:pk>/", AdminUserDetailView.as_view(), name="admin_user_detail"),
    path(
        "users/<int:pk>/reset-password/",
        AdminUserPasswordResetView.as_view(),
        name="admin_user_password_reset",
    ),
    path(
        "users/<int:pk>/deactivate/",
        AdminUserDeactivateView.as_view(),
        name="admin_user_deactivate",
    ),
]
