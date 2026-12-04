
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from . import verification
from . import parent_views


app_name = "accounts"

urlpatterns = [
    # General authentication
    path("login/", views.user_login, name="user_login"),
    path("register/", views.register, name="register"),
    path("logout/", views.user_logout, name="user_logout"),

    # Parent authentication and dashboard
    path(
        "parent/register/",
        parent_views.parent_register,
        name="parent_register",
    ),
    path(
        "parent/login/",
        parent_views.parent_login,
        name="parent_login",
    ),
    path(
        "parent/dashboard/",
        parent_views.parent_dashboard,
        name="parent_dashboard",
    ),

    # Optional parent connection
    path(
        "parent/create-invitation/",
        parent_views.create_parent_invitation,
        name="create_parent_invitation",
    ),
    path(
        "parent/redeem-invitation/",
        parent_views.redeem_parent_invitation,
        name="redeem_parent_invitation",
    ),

    # Email verification
    path(
        "verification-pending/",
        verification.verification_pending,
        name="verification_pending",
    ),
    path(
        "verify-email/<str:token>/",
        views.verify_email,
        name="verify_email",
    ),
    path(
        "resend-verification/",
        verification.resend_verification,
        name="resend_verification",
    ),

    # Phone verification
    path(
        "send-phone-verification/",
        views.send_phone_verification,
        name="send_phone_verification",
    ),
    path(
        "verify-phone/",
        views.verify_phone_page,
        name="verify_phone",
    ),

    # Password reset
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="accounts/password_reset_form.html",
            email_template_name="accounts/password_reset_email.html",
            subject_template_name="accounts/password_reset_subject.txt",
            success_url="/accounts/password-reset/done/",
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="accounts/password_reset_confirm.html",
            success_url="/accounts/reset/done/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
]
