
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from .models import User, StudentProfile


class PupilAuraSocialAccountAdapter(DefaultSocialAccountAdapter):
    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)

        email = (data.get("email") or "").strip().lower()
        if email and not user.username:
            user.username = User.objects._generate_username(email)

        return user

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)

        if user.is_superuser or user.role in (
            User.Role.ADMIN,
            User.Role.PARENT,
        ):
            return user

        user.role = User.Role.STUDENT
        user.email_verified = True
        user.save(update_fields=["role", "email_verified"])

        StudentProfile.objects.get_or_create(user=user)
        return user
