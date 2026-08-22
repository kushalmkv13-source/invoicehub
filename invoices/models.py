from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from customers.models import Customer
from products.models import Product
from organizations.models import Organization


MONEY = Decimal("0.01")


class Invoice(models.Model):

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("issued", "Issued"),
        ("partially_paid", "Partially Paid"),
        ("paid", "Paid"),
        ("overdue", "Overdue"),
        ("cancelled", "Cancelled"),
        ("void", "Void"),
    ]

    GST_TYPE_CHOICES = [
        ("intra", "CGST + SGST"),
        ("inter", "IGST"),
    ]

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="invoices",
        null=True,
        blank=True,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="invoices",
    )

    invoice_number = models.CharField(max_length=40)

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="invoices",
    )

    invoice_date = models.DateField(
        default=timezone.localdate
    )

    due_date = models.DateField(
        null=True,
        blank=True
    )

    place_of_supply = models.CharField(
        max_length=100,
        blank=True
    )

    gst_type = models.CharField(
        max_length=10,
        choices=GST_TYPE_CHOICES,
        default="intra",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    notes = models.TextField(blank=True)

    terms = models.TextField(blank=True)

    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    discount_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    taxable_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    cgst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    sgst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    igst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    gst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    grand_total = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    amount_paid = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    balance_due = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "invoice_number"],
                name="unique_invoice_number_per_org",
            )
        ]

        indexes = [
            models.Index(
                fields=["organization", "status"]
            ),
            models.Index(
                fields=["organization", "invoice_date"]
            ),
            models.Index(
                fields=["invoice_number"]
            ),
        ]

    def recalculate(self, save=True):

        items = list(self.items.all())

        # -----------------------------
        # Invoice totals
        # -----------------------------

        self.subtotal = sum(
            (item.line_subtotal for item in items),
            Decimal("0"),
        )

        self.discount_amount = sum(
            (item.discount_amount for item in items),
            Decimal("0"),
        )

        self.taxable_amount = sum(
            (item.taxable_amount for item in items),
            Decimal("0"),
        )

        self.gst_amount = sum(
            (item.tax_amount for item in items),
            Decimal("0"),
        )

        # -----------------------------
        # GST split
        # -----------------------------

        if self.gst_type == "inter":

            self.igst_amount = self.gst_amount

            self.cgst_amount = Decimal("0")
            self.sgst_amount = Decimal("0")

        else:

            self.igst_amount = Decimal("0")

            self.cgst_amount = (
                self.gst_amount / 2
            ).quantize(MONEY)

            self.sgst_amount = (
                self.gst_amount - self.cgst_amount
            )

        # -----------------------------
        # Grand total
        # -----------------------------

        self.grand_total = (
            self.taxable_amount + self.gst_amount
        ).quantize(MONEY)

        # -----------------------------
        # Payments
        # -----------------------------

        if self.pk:

            self.amount_paid = sum(
                (
                    payment.amount
                    for payment in self.payments.filter(
                        status="completed"
                    )
                ),
                Decimal("0"),
            )

        else:

            self.amount_paid = Decimal("0")

        self.amount_paid = self.amount_paid.quantize(MONEY)

        # -----------------------------
        # Balance
        # -----------------------------

        self.balance_due = max(
            self.grand_total - self.amount_paid,
            Decimal("0"),
        ).quantize(MONEY)

        # -----------------------------
        # Status
        # -----------------------------

        if self.status not in {
            "cancelled",
            "void",
            "draft",
        }:

            if (
                self.balance_due == Decimal("0")
                and self.grand_total > Decimal("0")
            ):

                self.status = "paid"

            elif self.amount_paid > Decimal("0"):

                self.status = "partially_paid"

            elif (
                self.due_date
                and self.due_date < timezone.localdate()
            ):

                self.status = "overdue"

            else:

                self.status = "issued"

        # -----------------------------
        # Save
        # -----------------------------

        if save:

            self.save(
                update_fields=[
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
                    "status",
                    "updated_at",
                ]
            )

    def __str__(self):
        return self.invoice_number


class InvoiceItem(models.Model):

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="invoice_items",
        null=True,
        blank=True,
    )

    description = models.CharField(
        max_length=255
    )

    hsn_sac = models.CharField(
        max_length=20,
        blank=True,
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[
            MinValueValidator(
                Decimal("0.001")
            )
        ],
    )

    unit = models.CharField(
        max_length=20,
        default="pcs",
    )

    unit_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0"))
        ],
    )

    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    gst_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=18,
    )

    line_subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    discount_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    taxable_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    tax_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    line_total = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    def save(self, *args, **kwargs):

        self.line_subtotal = (
            self.quantity * self.unit_price
        ).quantize(MONEY)

        self.discount_amount = (
            self.line_subtotal
            * self.discount_percent
            / Decimal("100")
        ).quantize(MONEY)

        self.taxable_amount = (
            self.line_subtotal
            - self.discount_amount
        ).quantize(MONEY)

        self.tax_amount = (
            self.taxable_amount
            * self.gst_rate
            / Decimal("100")
        ).quantize(MONEY)

        self.line_total = (
            self.taxable_amount
            + self.tax_amount
        ).quantize(MONEY)

        super().save(*args, **kwargs)


class CreditNote(models.Model):

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.PROTECT,
        related_name="credit_notes",
    )

    number = models.CharField(
        max_length=40,
        unique=True,
    )

    reason = models.TextField()

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[
            MinValueValidator(
                Decimal("0.01")
            )
        ],
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )