
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.models import User


def admin_required(view_func):
    """
    Allow only authenticated users who are:
    - assigned the ADMIN role,
    - staff members, or
    - superusers.
    """

    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        user = request.user

        if (
            getattr(user, "role", None) == User.Role.ADMIN
            or user.is_staff
            or user.is_superuser
        ):
            return view_func(request, *args, **kwargs)

        messages.error(
            request,
            "You do not have permission to access the PupilAura Admin Dashboard.",
        )

        return render(
            request,
            "admin_dashboard/access_denied.html",
            status=403,
        )

    return wrapped_view
