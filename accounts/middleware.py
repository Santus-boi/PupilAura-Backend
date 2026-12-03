from django.shortcuts import redirect
from django.urls import reverse


class RequireEmailVerificationMiddleware:
    """
    Prevent authenticated users from accessing protected pages
    until their email address has been verified.

    Account routes remain accessible so users can complete
    verification or manage their account.
    """

    EXEMPT_PREFIXES = (
        "/accounts/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)

        if (
            user
            and user.is_authenticated
            and not user.email_verified
        ):
            is_exempt = any(
                request.path.startswith(prefix)
                for prefix in self.EXEMPT_PREFIXES
            )

            if not is_exempt:
                return redirect(
                    reverse("accounts:verification_pending")
                )

        return self.get_response(request)