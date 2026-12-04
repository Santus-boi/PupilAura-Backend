
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _generate_username(self, email):
        base = email.split("@")[0].lower()
        base = "".join(
            char for char in base
            if char.isalnum() or char in "._-"
        )[:140] or "student"

        username = base
        counter = 1

        while self.model.objects.filter(username__iexact=username).exists():
            suffix = str(counter)
            username = f"{base[:150 - len(suffix)]}{suffix}"
            counter += 1

        return username

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")

        email = self.normalize_email(email).strip().lower()

        if not extra_fields.get("username"):
            extra_fields["username"] = self._generate_username(email)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", User.Role.ADMIN)
        extra_fields.setdefault("email_verified", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        if extra_fields.get("role") != User.Role.ADMIN:
            raise ValueError("Superuser must have the admin role.")

        return self.create_user(email=email, password=password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent / Guardian"
        ADMIN = "admin", "Admin"

    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
    )

    phone_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
    )

    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)

    profile_picture = models.ImageField(
        upload_to="profile_pictures/",
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.email

class PhoneVerificationChallenge(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="phone_verification_challenges",
    )

    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()

    attempts = models.PositiveSmallIntegerField(default=0)
    consumed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "consumed", "expires_at"],
                name="accounts_ph_user_id_9b1d6f_idx",
            ),
        ]

    def __str__(self):
        return f"Phone verification for {self.user.email}"

class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )

    education_level = models.CharField(max_length=100, blank=True)
    school = models.CharField(max_length=200, blank=True)
    class_name = models.CharField(max_length=100, blank=True)

    curriculum_level = models.ForeignKey(
        "learning.EducationLevel",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_profiles",
    )

    school_class = models.ForeignKey(
        "learning.SchoolClass",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_profiles",
    )

    def __str__(self):
        return f"Student Profile - {self.user.email}"


class TeacherProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="teacher_profile",
    )

    display_name = models.CharField(max_length=150, blank=True)
    bio = models.TextField(blank=True)
    qualifications = models.TextField(blank=True)
    specialization = models.CharField(max_length=200, blank=True)
    subjects = models.TextField(blank=True)
    experience = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.display_name or f"Teacher Profile - {self.user.email}"


class ParentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="parent_profile",
    )

    occupation = models.CharField(max_length=150, blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Parent Profile - {self.user.email}"


class ParentStudentLink(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending Approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        REVOKED = "revoked", "Revoked"

    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="linked_children",
    )

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="linked_parents",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_parent_links",
    )

    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["parent", "student"],
                name="unique_parent_student_link",
            ),
        ]
        indexes = [
            models.Index(
                fields=["parent", "status"],
                name="parent_link_status_idx",
            ),
            models.Index(
                fields=["student", "status"],
                name="student_link_status_idx",
            ),
        ]

    def clean(self):
        if self.parent_id and self.parent.role != User.Role.PARENT:
            raise ValidationError({
                "parent": "The selected account must be a parent account."
            })

        if self.student_id and self.student.role != User.Role.STUDENT:
            raise ValidationError({
                "student": "The selected account must be a student account."
            })

        if self.parent_id and self.student_id:
            if self.parent_id == self.student_id:
                raise ValidationError(
                    "A parent cannot be linked to their own account."
                )

    def __str__(self):
        return f"{self.parent.email} → {self.student.email}"


class StudentParentInvitation(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="parent_invitations",
    )

    code_hash = models.CharField(max_length=128, unique=True)

    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["student", "expires_at"],
                name="student_invite_expiry_idx",
            ),
        ]

    @property
    def is_valid(self):
        return (
            self.used_at is None
            and timezone.now() < self.expires_at
        )

    def __str__(self):
        return f"Parent invitation for {self.student.email}"
