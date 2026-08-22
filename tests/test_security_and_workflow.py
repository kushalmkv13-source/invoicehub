import pytest
from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from organizations.models import Organization,OrganizationMember
from customers.models import Customer
from invoices.models import Invoice,InvoiceItem
pytestmark=pytest.mark.django_db

def setup_user(name):
    u=User.objects.create_user(name,password="StrongPass@123",email=f"{name}@example.com")
    o=Organization.objects.create(name=f"{name} org",created_by=u)
    OrganizationMember.objects.create(organization=o,user=u,role="owner")
    c=Customer.objects.create(organization=o,user=u,full_name="Customer",phone=f"9{u.id:09d}")
    return u,o,c

def test_org_isolation():
    a,oa,ca=setup_user("alpha"); b,ob,cb=setup_user("beta")
    inv=Invoice.objects.create(organization=oa,user=a,invoice_number="INV-1",customer=ca)
    client=APIClient(); client.force_authenticate(b)
    assert client.get(f"/api/v1/invoices/{inv.id}/").status_code==404

def test_invoice_decimal_math():
    u,o,c=setup_user("math")
    inv=Invoice.objects.create(organization=o,user=u,invoice_number="INV-1",customer=c,gst_type="intra")
    InvoiceItem.objects.create(invoice=inv,description="Item",quantity=Decimal("2"),unit_price=Decimal("100"),discount_percent=Decimal("10"),gst_rate=Decimal("18"))
    inv.recalculate(); inv.refresh_from_db()
    assert inv.taxable_amount==Decimal("180.00")
    assert inv.gst_amount==Decimal("32.40")
    assert inv.grand_total==Decimal("212.40")
