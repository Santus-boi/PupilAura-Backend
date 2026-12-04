from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import (
    User,
    ParentProfile,
    ParentStudentLink,
    StudentParentInvitation,
)

from .admin_access import admin_required


# ============================================================
# PARENT MANAGEMENT OVERVIEW
# ============================================================

@admin_required
def parent_overview(request):
    total_parents = User.objects.filter(
        role=User.Role.PARENT
    ).count()

    total_connections = ParentStudentLink.objects.count()

    pending_connections = ParentStudentLink.objects.filter(
        status=ParentStudentLink.Status.PENDING
    ).count()

    approved_connections = ParentStudentLink.objects.filter(
        status=ParentStudentLink.Status.APPROVED
    ).count()

    total_invitations = StudentParentInvitation.objects.count()

    recent_connections = (
        ParentStudentLink.objects
        .select_related("parent", "student")
        .order_by("-created_at")[:8]
    )

    context = {
        "total_parents": total_parents,
        "total_connections": total_connections,
        "pending_connections": pending_connections,
        "approved_connections": approved_connections,
        "total_invitations": total_invitations,
        "recent_connections": recent_connections,
        "nav_active": "parents",
    }

    return render(
        request,
        "admin_dashboard/parents/overview.html",
        context,
    )


# ============================================================
# PARENT ACCOUNTS
# ============================================================

@admin_required
def parent_accounts(request):
    parents = (
        User.objects
        .filter(role=User.Role.PARENT)
        .select_related("parent_profile")
        .order_by("-date_joined")
    )

    search = request.GET.get("q", "").strip()

    if search:
        parents = parents.filter(
            Q(email__icontains=search)
            | Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
            | Q(phone_number__icontains=search)
        )

    context = {
        "parents": parents,
        "parent_count": parents.count(),
        "search": search,
        "nav_active": "parent_accounts",
    }

    return render(
        request,
        "admin_dashboard/parents/accounts.html",
        context,
    )


# ============================================================
# PARENT CONNECTIONS
# ============================================================

@admin_required
def parent_connections(request):
    connections = (
        ParentStudentLink.objects
        .select_related(
            "parent",
            "student",
            "approved_by",
        )
        .order_by("-created_at")
    )

    status = request.GET.get("status", "").strip()

    valid_statuses = {
        choice[0]
        for choice in ParentStudentLink.Status.choices
    }

    if status in valid_statuses:
        connections = connections.filter(status=status)
    else:
        status = ""

    search = request.GET.get("q", "").strip()

    if search:
        connections = connections.filter(
            Q(parent__email__icontains=search)
            | Q(parent__first_name__icontains=search)
            | Q(parent__last_name__icontains=search)
            | Q(student__email__icontains=search)
            | Q(student__first_name__icontains=search)
            | Q(student__last_name__icontains=search)
        )

    context = {
        "connections": connections,
        "connection_count": connections.count(),
        "pending_count": ParentStudentLink.objects.filter(
            status=ParentStudentLink.Status.PENDING
        ).count(),
        "approved_count": ParentStudentLink.objects.filter(
            status=ParentStudentLink.Status.APPROVED
        ).count(),
        "rejected_count": ParentStudentLink.objects.filter(
            status=ParentStudentLink.Status.REJECTED
        ).count(),
        "selected_status": status,
        "search": search,
        "status_choices": ParentStudentLink.Status.choices,
        "nav_active": "parent_connections",
    }

    return render(
        request,
        "admin_dashboard/parents/connections.html",
        context,
    )


# ============================================================
# APPROVE OR REJECT PARENT CONNECTION
# ============================================================

@admin_required
@require_POST
def parent_connection_action(request, connection_id):
    connection = get_object_or_404(
        ParentStudentLink.objects.select_related(
            "parent",
            "student",
        ),
        id=connection_id,
    )

    action = request.POST.get("action", "").strip()

    if connection.status != ParentStudentLink.Status.PENDING:
        messages.warning(
            request,
            "This connection request has already been processed.",
        )
        return redirect("admin_dashboard:parent_connections")

    if action == "approve":
        connection.status = ParentStudentLink.Status.APPROVED
        connection.approved_by = request.user
        connection.approved_at = timezone.now()

        connection.save(
            update_fields=[
                "status",
                "approved_by",
                "approved_at",
                "updated_at",
            ]
        )

        messages.success(
            request,
            "Parent connection approved successfully.",
        )

    elif action == "reject":
        connection.status = ParentStudentLink.Status.REJECTED
        connection.approved_by = None
        connection.approved_at = None

        connection.save(
            update_fields=[
                "status",
                "approved_by",
                "approved_at",
                "updated_at",
            ]
        )

        messages.success(
            request,
            "Parent connection rejected.",
        )

    else:
        messages.error(
            request,
            "Invalid connection action.",
        )

    return redirect("admin_dashboard:parent_connections")


# ============================================================
# PARENT INVITATIONS
# ============================================================

@admin_required
def parent_invitations(request):
    invitations = (
        StudentParentInvitation.objects
        .select_related("student")
        .order_by("-created_at")
    )

    search = request.GET.get("q", "").strip()

    if search:
        invitations = invitations.filter(
            Q(student__email__icontains=search)
            | Q(student__first_name__icontains=search)
            | Q(student__last_name__icontains=search)
        )

    context = {
        "invitations": invitations,
        "invitation_count": invitations.count(),
        "search": search,
        "nav_active": "parent_invitations",
    }

    return render(
        request,
        "admin_dashboard/parents/invitations.html",
        context,
    )