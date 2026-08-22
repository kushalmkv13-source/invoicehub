from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from organizations.models import Organization,OrganizationMember
from customers.models import Customer
from products.models import Product
class Command(BaseCommand):
    help="Create idempotent demo data"
    def handle(self,*args,**kwargs):
        user,_=User.objects.get_or_create(username="demo",defaults={"email":"demo@example.com","first_name":"Demo"})
        user.set_password("Demo@12345"); user.save()
        org,_=Organization.objects.get_or_create(name="Demo Traders",created_by=user)
        OrganizationMember.objects.get_or_create(organization=org,user=user,defaults={"role":"owner"})
        Customer.objects.get_or_create(organization=org,user=user,phone="9000000000",defaults={"full_name":"Sample Customer","state":"Andhra Pradesh"})
        Product.objects.get_or_create(organization=org,user=user,sku="DEMO-001",defaults={"product_name":"Demo Product","price":"100.00","gst":"18.00","stock":"50"})
        self.stdout.write(self.style.SUCCESS("Demo login: demo / Demo@12345"))
