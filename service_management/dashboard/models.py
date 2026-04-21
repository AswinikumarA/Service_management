from django.db import models
import base64

# ==================== READ-ONLY MODEL (Reads from Booking App) ====================

class PartnerApplication(models.Model):
    """Read-only model for solo partner applications from booking app"""
    
    SERVICE_CHOICES = [
        ('Electrician', '⚡ Electrician'),
        ('Plumber', '💧 Plumber'),
        ('Carpenter', '🪚 Carpenter'),
        ('Painter', '🎨 Painter'),
        ('Cleaner', '🧹 Cleaner'),
        ('AC Technician', '❄️ AC Technician'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    # Personal Information
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    dob = models.DateField(null=True, blank=True)
    
    # Login Credentials
    username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    password = models.CharField(max_length=128, null=True, blank=True)  # Store hashed password
    
    # Professional Information
    service_category = models.CharField(max_length=50, choices=SERVICE_CHOICES)
    experience = models.IntegerField()
    skills = models.TextField(blank=True)
    
    # Location
    address = models.TextField()
    city = models.CharField(max_length=100)
    service_radius = models.IntegerField(default=10)
    
    # Availability
    work_start = models.TimeField(default='09:00')
    work_end = models.TimeField(default='18:00')
    working_days = models.CharField(max_length=100, blank=True)
    max_jobs_per_day = models.IntegerField(default=5)
    
    # Pricing
    base_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Bank Details
    bank_account_number = models.CharField(max_length=50, blank=True)
    ifsc_code = models.CharField(max_length=20, blank=True)
    upi_id = models.CharField(max_length=100, blank=True)
    
    # Documents
    profile_photo = models.CharField(max_length=500, blank=True)
    aadhar_card = models.CharField(max_length=500, blank=True)
    pan_card = models.CharField(max_length=500, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'bookings_partnerapplication'  # Points to booking app's table
        managed = False  # Read-only
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.service_category}"


class CorporatePartnerApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    DESIGNATION_CHOICES = [
        ('CEO', 'CEO / Managing Director'),
        ('Director', 'Director'),
        ('Manager', 'Manager'),
        ('Authorized Signatory', 'Authorized Signatory'),
        ('Other', 'Other'),
    ]
    
    # Company Information
    company_name = models.CharField(max_length=200)
    company_email = models.EmailField()
    company_phone = models.CharField(max_length=15)
    gst_number = models.CharField(max_length=50)
    company_pan = models.CharField(max_length=50)
    year_estd = models.IntegerField(null=True, blank=True)
    
    # Authorized Person
    auth_person_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=50, choices=DESIGNATION_CHOICES)
    auth_phone = models.CharField(max_length=15)
    auth_email = models.EmailField()
    
    # Login Credentials
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=128)
    
    # Business Services
    service_categories = models.TextField()
    employee_count = models.IntegerField()
    license_number = models.CharField(max_length=100, blank=True, null=True)
    service_areas = models.TextField(blank=True, null=True)
    
    # Location
    office_address = models.TextField()
    city = models.CharField(max_length=100)
    branches = models.TextField(blank=True, null=True)
    service_radius = models.IntegerField(default=20)
    latitude = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    
    # Business Hours
    work_start = models.TimeField(default='09:00')
    work_end = models.TimeField(default='18:00')
    working_days = models.CharField(max_length=100, blank=True, null=True)
    available_staff = models.IntegerField(default=5)
    
    # Pricing
    base_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bulk_discount = models.IntegerField(default=0)
    
    # Bank Details
    account_holder = models.CharField(max_length=200, blank=True, null=True)
    bank_account_number = models.CharField(max_length=50, blank=True, null=True)
    ifsc_code = models.CharField(max_length=20, blank=True, null=True)
    upi_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Documents
    company_logo = models.FileField(upload_to='corporate/logos/', blank=True, null=True)
    gst_certificate = models.FileField(upload_to='corporate/documents/', blank=True, null=True)
    company_pan_file = models.FileField(upload_to='corporate/documents/', blank=True, null=True)
    incorporation_cert = models.FileField(upload_to='corporate/documents/', blank=True, null=True)
    auth_id_proof = models.FileField(upload_to='corporate/documents/', blank=True, null=True)
    
    # Status Fields
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True, null=True)
    
    # Availability for booking assignment
    is_active = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    current_jobs = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.IntegerField(null=True, blank=True)
    
    class Meta:
        db_table = 'corporate_partner_applications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company_name} - {self.username}"



# ==================== SERVICE PARTNER MODEL ====================

class ServicePartner(models.Model):
    PARTNER_TYPE_CHOICES = [
        ('corporate', 'Corporate Partner'),
        ('solo', 'Solo Partner'),
    ]

    name = models.CharField(max_length=200)
    partner_type = models.CharField(max_length=20, choices=PARTNER_TYPE_CHOICES)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.get_partner_type_display()})"


# ==================== CATEGORY MODELS ====================

class Category(models.Model):
    name = models.CharField(max_length=100)
    image_data = models.BinaryField(blank=True, null=True)
    image_name = models.CharField(max_length=255, blank=True)
    image_type = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_category'
        managed = False

    def __str__(self):
        return self.name

    @property
    def image_base64(self):
        if self.image_data:
            encoded = base64.b64encode(self.image_data).decode('utf-8')
            return f"data:{self.image_type};base64,{encoded}"
        return None


class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='sub_categories')
    name = models.CharField(max_length=100)
    image_data = models.BinaryField(blank=True, null=True)
    image_name = models.CharField(max_length=255, blank=True)
    image_type = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_subcategory'
        managed = False
        ordering = ['name']

    def __str__(self):
        return f"{self.category.name} → {self.name}"

    @property
    def image_base64(self):
        if self.image_data:
            encoded = base64.b64encode(self.image_data).decode('utf-8')
            return f"data:{self.image_type};base64,{encoded}"
        return None


class RatePlan(models.Model):
    PLAN_TYPE_CHOICES = [
        ('hourly', 'Per Hour'),
        ('fixed', 'Fixed Price'),
        ('daily', 'Per Day'),
        ('package', 'Package'),
        ('emergency', 'Emergency'),
        ('contract', 'Contract'),
    ]
    
    PLAN_FOR_CHOICES = [
        ('b2c', 'Individual Customer'),
        ('b2b', 'Corporate Client'),
        ('both', 'Both'),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    sub_category = models.ForeignKey(SubCategory, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPE_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)
    min_hours = models.IntegerField(default=1)
    description = models.TextField(blank=True)
    plan_for = models.CharField(max_length=10, choices=PLAN_FOR_CHOICES, default='both')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_rateplan'
        managed = False

    def __str__(self):
        return self.name


# ==================== BOOKING MODEL (Unmanaged - Reads from booking app) ====================

class Booking(models.Model):

    """Read-only model for bookings from booking application"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('assigned', 'Assigned to Partner'),
        ('in_progress', 'Service In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    booking_id = models.CharField(max_length=50, unique=True)
    user_id = models.BigIntegerField(null=True, blank=True)  # User ID reference
    service_name = models.CharField(max_length=100)
    plan_name = models.CharField(max_length=100, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    gst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    preferred_date = models.DateField()
    preferred_time = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=15)
    customer_email = models.EmailField(max_length=100)
    customer_address = models.TextField()
    special_instructions = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    assigned_partner_id = models.IntegerField(null=True, blank=True)
    assigned_partner_name = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    partner_phone = models.CharField(max_length=15, blank=True, null=True)
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        db_table = 'bookings_booking'  # Points to booking app's table
        managed = False  # Django won't create/modify this table
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.booking_id} - {self.customer_name}"

from django.contrib.auth.models import User
from django.db import models
from django.conf import settings

class Partner(models.Model):
    PARTNER_TYPE_CHOICES = [
        ('solo', 'Solo Partner'),
        ('corporate', 'Corporate Partner'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
    ]
    
    # User relationship (for login)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='partner_profile')
    
    # Partner Type
    partner_type = models.CharField(max_length=20, choices=PARTNER_TYPE_CHOICES)
    
    # Personal/Company Information
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    
    # Professional Information
    service_category = models.CharField(max_length=100, blank=True, null=True)
    experience = models.IntegerField(default=0)
    skills = models.TextField(blank=True)
    
    # Location
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    service_radius = models.IntegerField(default=10)
    
    # Availability
    work_start = models.TimeField(default='09:00')
    work_end = models.TimeField(default='18:00')
    working_days = models.CharField(max_length=100, blank=True)
    max_jobs_per_day = models.IntegerField(default=5)
    
    # Pricing
    base_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Bank Details
    bank_account_number = models.CharField(max_length=50, blank=True)
    ifsc_code = models.CharField(max_length=20, blank=True)
    upi_id = models.CharField(max_length=100, blank=True)
    
    # Documents
    profile_photo = models.ImageField(upload_to='partners/profile/', blank=True, null=True)
    aadhar_card = models.FileField(upload_to='partners/documents/', blank=True, null=True)
    pan_card = models.FileField(upload_to='partners/documents/', blank=True, null=True)
    
    # Corporate specific (optional)
    company_name = models.CharField(max_length=200, blank=True, null=True)
    gst_number = models.CharField(max_length=50, blank=True, null=True)
    company_pan = models.CharField(max_length=50, blank=True, null=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_available = models.BooleanField(default=True)
    current_jobs = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.IntegerField(null=True, blank=True)
    
    class Meta:
        db_table = 'dashboard_partners'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.get_partner_type_display()}"
    
    @property
    def is_available_for_booking(self):
        return self.status == 'active' and self.is_available and self.current_jobs < self.max_jobs_per_day