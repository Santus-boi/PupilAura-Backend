
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

from .models import User


class EmailUsernamePhoneBackend(ModelBackend):
    """
    Authenticate with email, username, or a verified phone number.
    Email verification is required before password login.
    Phone login is allowed only after phone verification.
    """

    def authenticate(
        self,
        request,
        username=None,
        password=None,
        login_identifier=None,
        **kwargs,
    ):
        identifier = login_identifier or username or kwargs.get("email")

        if not identifier or not password:
            return None

        identifier = identifier.strip()

        user = User.objects.filter(
            Q(email__iexact=identifier)
            | Q(username__iexact=identifier)
        ).first()

        if user is None and identifier:
            user = User.objects.filter(
                phone_number=identifier,
                phone_verified=True,
            ).first()

        if user is None:
            return None

        if not user.is_active or not user.check_password(password):
            return None

        # Email verification is mandatory for all password-based accounts.
        if not user.email_verified:
            return None

        # If the identifier is a phone number, require phone verification.
        if user.phone_number == identifier and not user.phone_verified:
            return None

        return user
