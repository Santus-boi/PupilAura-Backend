
from django.contrib import admin, messages
from django.utils import timezone

from .models import (
    User,
    StudentProfile,
    TeacherProfile,
    ParentProfile,
    ParentStudentLink,
    StudentParentInvitation,
    PhoneVerificationChallenge,
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        "username",
        "email",
        "phone_number",
        "role",
        "email_verified",
        "phone_verified",
        "is_staff",
        "is_active",
        "date_joined",
    )

    list_filter = (
        "role",
        "email_verified",
        "phone_verified",
        "is_staff",
        "is_active",
    )

    search_fields = (
        "username",
        "email",
        "phone_number",
    )

    ordering = ("-date_joined",)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "education_level",
        "school",
        "class_name",
    )

    search_fields = (
        "user__username",
        "user__email",
        "school",
        "class_name",
    )

    list_filter = ("education_level",)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "display_name",
        "specialization",
        "experience",
    )

    search_fields = (
        "user__email",
        "display_name",
        "specialization",
    )

    list_filter = ("specialization",)


@admin.register(ParentProfile)
class ParentProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "occupation",
        "created_at",
    )

    search_fields = (
        "user__email",
        "user__first_name",
        "user__last_name",
    )

    readonly_fields = ("created_at",)


@admin.register(ParentStudentLink)
class ParentStudentLinkAdmin(admin.ModelAdmin):
    list_display = (
        "parent",
        "student",
        "status",
        "approved_by",
        "approved_at",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
        "approved_at",
    )

    search_fields = (
        "parent__email",
        "parent__first_name",
        "parent__last_name",
        "student__email",
        "student__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "approved_at",
    )

    actions = (
        "approve_parent_connections",
        "reject_parent_connections",
    )

    @admin.action(description="Approve selected parent connections")
    def approve_parent_connections(self, request, queryset):
        if not request.user.is_staff or not request.user.is_superuser:
            self.message_user(
                request,
                "Only a superuser administrator can approve connections.",
                level=messages.ERROR,
            )
            return

        approved_count = 0

        for link in queryset.select_related("parent", "student"):
            if (
                link.parent.role != User.Role.PARENT
                or link.student.role != User.Role.STUDENT
            ):
                continue

            link.status = ParentStudentLink.Status.APPROVED
            link.approved_by = request.user
            link.approved_at = timezone.now()

            link.save(
                update_fields=[
                    "status",
                    "approved_by",
                    "approved_at",
                    "updated_at",
                ]
            )

            approved_count += 1

        self.message_user(
            request,
            f"{approved_count} parent connection(s) approved.",
            level=messages.SUCCESS,
        )

    @admin.action(description="Reject selected parent connections")
    def reject_parent_connections(self, request, queryset):
        if not request.user.is_staff or not request.user.is_superuser:
            self.message_user(
                request,
                "Only a superuser administrator can reject connections.",
                level=messages.ERROR,
            )
            return

        rejected_count = 0

        for link in queryset:
            link.status = ParentStudentLink.Status.REJECTED
            link.approved_by = None
            link.approved_at = None

            link.save(
                update_fields=[
                    "status",
                    "approved_by",
                    "approved_at",
                    "updated_at",
                ]
            )

            rejected_count += 1

        self.message_user(
            request,
            f"{rejected_count} parent connection(s) rejected.",
            level=messages.WARNING,
        )


@admin.register(StudentParentInvitation)
class StudentParentInvitationAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "expires_at",
        "used_at",
        "created_at",
    )

    list_filter = (
        "expires_at",
        "used_at",
        "created_at",
    )

    search_fields = (
        "student__email",
        "student__username",
    )

    readonly_fields = (
        "student",
        "code_hash",
        "expires_at",
        "used_at",
        "created_at",
    )


@admin.register(PhoneVerificationChallenge)
class PhoneVerificationChallengeAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "expires_at",
        "attempts",
        "consumed",
        "created_at",
    )

    list_filter = ("consumed",)

    search_fields = (
        "user__email",
        "user__username",
    )

    readonly_fields = (
        "user",
        "code_hash",
        "expires_at",
        "attempts",
        "consumed",
        "created_at",
    )
