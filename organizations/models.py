import uuid
from django.conf import settings
from django.db import models
class Organization(models.Model):
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); name=models.CharField(max_length=180); legal_name=models.CharField(max_length=220,blank=True); gstin=models.CharField(max_length=15,blank=True); phone=models.CharField(max_length=20,blank=True); email=models.EmailField(blank=True); address=models.TextField(blank=True); state=models.CharField(max_length=100,blank=True); logo=models.ImageField(upload_to="organizations/logos/",blank=True,null=True); invoice_prefix=models.CharField(max_length=10,default="INV"); next_invoice_number=models.PositiveBigIntegerField(default=1); created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="organizations_created"); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
 def __str__(self): return self.name
class OrganizationMember(models.Model):
 ROLE_CHOICES=[("owner","Owner"),("admin","Admin"),("accountant","Accountant"),("staff","Staff")]
 organization=models.ForeignKey(Organization,on_delete=models.CASCADE,related_name="members"); user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="organization_memberships"); role=models.CharField(max_length=20,choices=ROLE_CHOICES,default="staff"); is_active=models.BooleanField(default=True); joined_at=models.DateTimeField(auto_now_add=True)
 class Meta: constraints=[models.UniqueConstraint(fields=["organization","user"],name="unique_org_member")]
 def __str__(self): return f"{self.organization} - {self.user}"
