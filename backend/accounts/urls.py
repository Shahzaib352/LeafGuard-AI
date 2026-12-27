from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    # AS-01 and AS-02
    path("register/", views.RegisterView.as_view(), name="register"),
    path("verify-email/", views.VerifyEmailView.as_view(), name="verify-email"),
    path("resend-verification/", views.ResendVerificationView.as_view(), name="resend-verification"),
    path("verification-status/", views.VerificationStatusView.as_view(), name="verification-status"),
    # AS-03
    path("login/", views.LoginView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("me/", views.MeView.as_view(), name="me"),
    path("me/export/", views.ExportDataView.as_view(), name="export-data"),
    path("me/delete/", views.DeleteAccountView.as_view(), name="delete-account"),
    # AS-05 (me/ above also accepts PATCH)
    path("change-password/", views.ChangePasswordView.as_view(), name="change-password"),
    # AS-04
    path("password-reset/", views.PasswordResetRequestView.as_view(), name="password-reset"),
    path("password-reset/check/", views.PasswordResetCheckView.as_view(), name="password-reset-check"),
    path("password-reset/confirm/", views.PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
]
