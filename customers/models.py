from django.conf import settings
from django.db import models
from organizations.models import Organization
class Customer(models.Model):
 organization=models.ForeignKey(Organization,on_delete=models.CASCADE,related_name="customers",null=True,blank=True); user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="customers"); full_name=models.CharField(max_length=120); business_name=models.CharField(max_length=180,blank=True); phone=models.CharField(max_length=20); email=models.EmailField(blank=True); gst_number=models.CharField(max_length=15,blank=True); billing_address=models.TextField(blank=True); shipping_address=models.TextField(blank=True); address=models.TextField(blank=True); city=models.CharField(max_length=100,blank=True); state=models.CharField(max_length=100,blank=True); pincode=models.CharField(max_length=10,blank=True); credit_limit=models.DecimalField(max_digits=14,decimal_places=2,default=0); is_archived=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
 class Meta: constraints=[models.UniqueConstraint(fields=["organization","phone"],name="unique_customer_phone_per_org")]; indexes=[models.Index(fields=["organization","full_name"])]
 def __str__(self): return self.full_name
