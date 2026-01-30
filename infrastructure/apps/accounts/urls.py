from django.urls import path
from .views import (
    LogoutUserView,
    RefreshTokenView,
    RegisterUserView,
    AdminRegisterStaffView,
    LoginUserView,
    RequestPasswordResetView,
    ResetPasswordConfirmView,
    ActivateUserView,  # API Views
    LoginPageView,
    RegisterPageView,
    AdminRegisterStaffPageView,
    ForgotPasswordPageView,
    ResetPasswordConfirmPageView,
    DashboardView,
    LogoutPageView,
    HomePageView,
    UpdateUserProfileApiView,
    ProfileEditPageView,
)
from .admin import custom_admin_site


urlpatterns = [
    # API Endpoints (JSON)
    path("api/register/", RegisterUserView.as_view(), name="api_register"),
    path(
        "api/admin/register-staff/",
        AdminRegisterStaffView.as_view(),
        name="api_admin_register_staff",
    ),
    path("api/login/", LoginUserView.as_view(), name="api_login"),
    path("api/refresh/", RefreshTokenView.as_view(), name="api_refresh"),
    path("api/logout/", LogoutUserView.as_view(), name="api_logout"),
    path(
        "api/password-reset/",
        RequestPasswordResetView.as_view(),
        name="api_password_reset",
    ),
    path(
        "api/reset-password/confirm/",
        ResetPasswordConfirmView.as_view(),
        name="api_reset_confirm",
    ),
    path(
        "api/activate/",
        ActivateUserView.as_view(),
        name="api_activate",
    ),
    path(
        "api/profile/update/",
        UpdateUserProfileApiView.as_view(),
        name="api_update_profile",
    ),
    # UI Pages (HTML)
    path("login/", LoginPageView.as_view(), name="page_login"),
    path("register/", RegisterPageView.as_view(), name="page_register"),
    path(
        "admin/register-staff/",
        AdminRegisterStaffPageView.as_view(),
        name="page_admin_register_staff",
    ),
    path(
        "forgot-password/",
        ForgotPasswordPageView.as_view(),
        name="page_forgot_password",
    ),
    path(
        "reset-password/",
        ResetPasswordConfirmPageView.as_view(),
        name="page_reset_password",
    ),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("profile/edit/", ProfileEditPageView.as_view(), name="page_profile_edit"),
    path("logout/", LogoutPageView.as_view(), name="page_logout"),
    # Ruta raíz
    path("", HomePageView.as_view(), name="home"),
    path("admin/", custom_admin_site.urls),  # <-- new admin entry point
]
