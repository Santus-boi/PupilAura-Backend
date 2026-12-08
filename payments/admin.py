from django.contrib import admin
from django.db import transaction

from payments.models import (
    Gateway,
    PromoToken,
    Purchase,
    PurchaseSource,
    PurchaseStatus,
    WebhookEvent,
)
from payments.services import grant_access, revoke_access

# ==============================================================
# PURCHASE
# ==============================================================

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "content_type",
        "content_id",
        "status",
        "amount",
        "currency",
        "source",
        "access_expires_at",
        "created_at",
    )

    list_filter = (
        "status",
        "content_type",
        "source",
        "gateway",
        "currency",
    )

    search_fields = (
        "student__email",
        "gateway_reference",
        "public_id",
    )

    readonly_fields = (
        "public_id",
        "created_at",
        "paid_at",
        "refunded_at",
    )

    actions = [
        "approve_manual_transfers",
        "mark_as_refunded",
    ]

    @admin.action(
        description="Approve selected manual transfers (90 days)"
    )
    def approve_manual_transfers(self, request, queryset):
        approved = 0
        skipped = 0

        for purchase_id in queryset.values_list("id", flat=True):
            with transaction.atomic():
                purchase = (
                    Purchase.objects
                    .select_for_update()
                    .get(pk=purchase_id)
                )

                # Only pending manual bank transfers can be approved.
                if (
                    purchase.status != PurchaseStatus.PENDING
                    or purchase.gateway != Gateway.MANUAL
                ):
                    skipped += 1
                    continue

                # Record this as an administrator-approved grant.
                purchase.source = PurchaseSource.ADMIN_GRANT
                purchase.save(update_fields=["source"])

                purchase.mark_paid(90)

                # Activate central enrollment and legacy access.
                grant_access(purchase)

                approved += 1

        if approved:
            self.message_user(
                request,
                f"Approved {approved} manual transfer(s) "
                "and granted 90-day access.",
            )

        if skipped:
            self.message_user(
                request,
                f"Skipped {skipped} purchase(s). "
                "Only pending manual bank transfers can be approved.",
            )

    
    @admin.action(
        description="Mark as refunded and revoke access"
    )
    def mark_as_refunded(self, request, queryset):
        refunded = 0
        skipped = 0

        for purchase_id in queryset.values_list("id", flat=True):
            with transaction.atomic():
                purchase = (
                    Purchase.objects
                    .select_for_update()
                    .get(pk=purchase_id)
                )

                if (
                    purchase.status != PurchaseStatus.PAID
                    or purchase.source != PurchaseSource.PAYMENT
                ):
                    skipped += 1
                    continue

                purchase.mark_refunded(revoke_access=True)

                revoke_access(
                    purchase,
                    reason=(
                        f"Purchase {purchase.gateway_reference} "
                        "was refunded."
                    ),
                )

                refunded += 1

        self.message_user(
            request,
            f"Marked {refunded} purchase(s) as refunded "
            "and updated programme access."
        )

        if skipped:
            self.message_user(
                request,
                f"Skipped {skipped} purchase(s). "
                "Only paid purchases from the payment source qualify."
            )


# ==============================================================
# PROMO TOKEN
# ==============================================================

@admin.register(PromoToken)
class PromoTokenAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "student",
        "is_used",
        "used_at",
        "expires_at",
        "created_at",
    )

    list_filter = ("is_used",)
    search_fields = ("code", "student__email")

    readonly_fields = ("used_at", "created_at")

    actions = ["mark_unused"]

    @admin.action(description="Reset selected tokens to unused")
    def mark_unused(self, request, queryset):
        queryset.update(is_used=False, used_at=None)
        self.message_user(request, "Tokens reset.")


# ==============================================================
# WEBHOOK EVENT
# ==============================================================

@admin.register(WebhookEvent)
class WebhookEventAdmin(admin.ModelAdmin):

    list_display = (
        "gateway",
        "event_id",
        "event_type",
        "reference",
        "signature_valid",
        "processed",
        "created_at",
    )

    list_filter = ("gateway", "processed", "signature_valid")
    search_fields = ("event_id", "reference")

    readonly_fields = (
        "gateway",
        "event_id",
        "event_type",
        "reference",
        "payload",
        "signature_valid",
        "created_at",
    )