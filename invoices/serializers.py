from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from organizations.models import Organization
from payments.models import Payment

from .models import Invoice, InvoiceItem, CreditNote


class InvoiceItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = InvoiceItem
        exclude = ["invoice"]


class InvoiceSerializer(serializers.ModelSerializer):

    items = InvoiceItemSerializer(many=True)

    customer_name = serializers.CharField(
        source="customer.full_name",
        read_only=True
    )

    # Payment method comes from the frontend.
    # It is not an Invoice model field, so we define it explicitly.
    payment_method = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True
    )

    class Meta:
        model = Invoice

        fields = [
            "id",
            "organization",
            "user",
            "invoice_number",
            "customer",
            "customer_name",
            "invoice_date",
            "due_date",
            "place_of_supply",
            "gst_type",
            "status",

            # Payment method from frontend
            "payment_method",

            "notes",
            "terms",
            "subtotal",
            "discount_amount",
            "taxable_amount",
            "cgst_amount",
            "sgst_amount",
            "igst_amount",
            "gst_amount",
            "grand_total",
            "amount_paid",
            "balance_due",
            "created_at",
            "updated_at",
            "items",
        ]

        read_only_fields = [
            "user",
            "invoice_number",
            "subtotal",
            "discount_amount",
            "taxable_amount",
            "cgst_amount",
            "sgst_amount",
            "igst_amount",
            "gst_amount",
            "grand_total",
            "amount_paid",
            "balance_due",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):

        request = self.context["request"]

        organization = attrs.get(
            "organization",
            getattr(self.instance, "organization", None)
        )

        customer = attrs.get(
            "customer",
            getattr(self.instance, "customer", None)
        )

        # -----------------------------------------
        # ORGANIZATION VALIDATION
        # -----------------------------------------

        if organization:

            if not organization.members.filter(
                user=request.user,
                is_active=True
            ).exists():

                raise serializers.ValidationError(
                    "You are not a member of this organization."
                )

        # -----------------------------------------
        # CUSTOMER VALIDATION
        # -----------------------------------------

        if customer:

            if (
                customer.user_id != request.user.id
                and not (
                    organization
                    and getattr(
                        customer,
                        "organization_id",
                        None
                    ) == organization.id
                )
            ):

                raise serializers.ValidationError(
                    "Invalid customer."
                )

        # -----------------------------------------
        # PAYMENT VALIDATION
        # -----------------------------------------

        status = attrs.get(
            "status",
            getattr(self.instance, "status", "draft")
        )

        payment_method = attrs.get(
            "payment_method",
            ""
        )

        if status == "paid" and not payment_method:

            raise serializers.ValidationError({
                "payment_method":
                    "Payment method is required for a paid invoice."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        # -----------------------------------------
        # SEPARATE ITEMS
        # -----------------------------------------

        items = validated_data.pop(
            "items",
            []
        )

        request = self.context["request"]

        # -----------------------------------------
        # GET PAYMENT METHOD
        # -----------------------------------------

        payment_method = validated_data.pop(
            "payment_method",
            ""
        )

        # -----------------------------------------
        # GET REQUESTED STATUS
        # -----------------------------------------

        requested_status = validated_data.get(
            "status",
            "draft"
        )

        # -----------------------------------------
        # ORGANIZATION
        # -----------------------------------------

        organization = validated_data["organization"]

        organization = (
            Organization.objects
            .select_for_update()
            .get(pk=organization.pk)
        )

        # -----------------------------------------
        # GENERATE INVOICE NUMBER
        # -----------------------------------------

        invoice_number = (
            f"{organization.invoice_prefix}-"
            f"{organization.next_invoice_number:06d}"
        )

        organization.next_invoice_number += 1

        organization.save(
            update_fields=[
                "next_invoice_number"
            ]
        )

        # -----------------------------------------
        # CREATE INVOICE
        # -----------------------------------------

        invoice = Invoice.objects.create(
            user=request.user,
            invoice_number=invoice_number,
            **validated_data
        )

        # -----------------------------------------
        # CREATE INVOICE ITEMS
        # -----------------------------------------

        for item in items:

            InvoiceItem.objects.create(
                invoice=invoice,
                **item
            )

        # -----------------------------------------
        # CALCULATE TOTALS
        # -----------------------------------------

        invoice.recalculate()

        # -----------------------------------------
        # PAID INVOICE
        # -----------------------------------------

        if requested_status == "paid":

            method_map = {
                "Cash": "cash",
                "UPI": "upi",
                "Card": "card",
                "Bank": "bank",
                "Cheque": "cheque",

                # Also accept lowercase values
                "cash": "cash",
                "upi": "upi",
                "card": "card",
                "bank": "bank",
                "cheque": "cheque",
            }

            method = method_map.get(
                payment_method
            )

            if not method:

                raise serializers.ValidationError({
                    "payment_method":
                        "Invalid payment method."
                })

            # -------------------------------------
            # CREATE COMPLETED PAYMENT
            # -------------------------------------

            Payment.objects.create(
                invoice=invoice,
                received_by=request.user,
                amount=invoice.grand_total,
                method=method,
                reference="",
                paid_at=timezone.now(),
                status="completed",
                notes="Payment received with invoice creation",
            )

            # Payment.save() already calls
            # invoice.recalculate().
            #
            # This results in:
            #
            # amount_paid = grand_total
            # balance_due = 0
            # status = paid

            invoice.refresh_from_db()

        return invoice

    @transaction.atomic
    def update(
        self,
        instance,
        validated_data
    ):

        items = validated_data.pop(
            "items",
            None
        )

        # payment_method is not an Invoice field
        # so remove it if supplied during update.
        validated_data.pop(
            "payment_method",
            None
        )

        # -----------------------------------------
        # UPDATE INVOICE FIELDS
        # -----------------------------------------

        for key, value in validated_data.items():

            setattr(
                instance,
                key,
                value
            )

        instance.save()

        # -----------------------------------------
        # UPDATE ITEMS
        # -----------------------------------------

        if items is not None:

            instance.items.all().delete()

            for item in items:

                InvoiceItem.objects.create(
                    invoice=instance,
                    **item
                )

        # -----------------------------------------
        # RECALCULATE
        # -----------------------------------------

        instance.recalculate()

        return instance


class CreditNoteSerializer(serializers.ModelSerializer):

    class Meta:
        model = CreditNote
        fields = "__all__"