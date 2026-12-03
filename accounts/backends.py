
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

from .models import User


class EmailUsernamePhoneBackend(ModelBackend):
    """
    Authenticate with email, username, or a verified phone number.

    Email verification is handled after login by the verification
    page and verification middleware.

    Phone-number login still requires phone verification.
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

        if user is None:
            user = User.objects.filter(
                phone_number=identifier,
                phone_verified=True,
            ).first()

        if user is None:
            return None

        if not user.is_active or not user.check_password(password):
            return None

        # Phone-number login is allowed only after phone verification.
        if user.phone_number == identifier and not user.phone_verified:
            return None

        # Unverified email accounts may log in, but middleware
        # will restrict access until email verification is complete.
        return user
