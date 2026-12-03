
from django.contrib import admin
from .models import User, StudentProfile, TeacherProfile, PhoneVerificationChallenge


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
    search_fields = ("user__email", "user__username")
    readonly_fields = (
        "user",
        "code_hash",
        "expires_at",
        "attempts",
        "consumed",
        "created_at",
    )
