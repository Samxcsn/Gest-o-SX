from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    TenantViewSet,
    csrf,
    health,
    session_login,
    session_logout,
    session_register,
    session_reset_confirm,
    session_reset_request,
    session_resend_verification,
    session_verify_email,
)

router = DefaultRouter()
router.register("tenants", TenantViewSet, basename="tenant")
urlpatterns = [
    path("health/", health),
    path("csrf/", csrf),
    path("auth/login/", session_login),
    path("auth/register/", session_register),
    path("auth/logout/", session_logout),
    path("auth/verify-email/", session_verify_email),
    path("auth/verify-email/resend/", session_resend_verification),
    path("auth/password-reset/", session_reset_request),
    path("auth/password-reset/confirm/", session_reset_confirm),
    path("", include(router.urls)),
    path("customers/", include("apps.customers.urls")),
    path("products/", include("apps.catalog.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("sales/", include("apps.sales.urls")),
    path("finance/", include("apps.finance.urls")),
]
