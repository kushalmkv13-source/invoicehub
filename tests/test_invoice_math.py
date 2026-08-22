from decimal import Decimal
import pytest
from django.contrib.auth.models import User
from organizations.models import Organization, OrganizationMember
from customers.models import Customer
from invoices.models import Invoice, InvoiceItem

@pytest.mark.django_db
def test_invoice_totals_are_calculated_server_side():
    user = User.objects.create_user('owner', password='StrongPass123!')
    org = Organization.objects.create(name='Demo', created_by=user)
    OrganizationMember.objects.create(organization=org, user=user, role='owner')
    customer = Customer.objects.create(user=user, organization=org, full_name='Customer', phone='9999999999')
    invoice = Invoice.objects.create(user=user, organization=org, invoice_number='INV-000001', customer=customer)
    InvoiceItem.objects.create(invoice=invoice, description='Service', quantity=2, unit_price=Decimal('100.00'), discount_percent=Decimal('10'), gst_rate=Decimal('18'))
    invoice.recalculate()
    assert invoice.subtotal == Decimal('200.00')
    assert invoice.taxable_amount == Decimal('180.00')
    assert invoice.gst_amount == Decimal('32.40')
    assert invoice.grand_total == Decimal('212.40')
