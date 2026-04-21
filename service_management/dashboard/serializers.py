from rest_framework import serializers
from .models import Category, SubCategory, RatePlan, ServicePartner, Booking

# ==================== CATEGORY SERIALIZER ====================

class CategorySerializer(serializers.ModelSerializer):
    subcategories_count = serializers.IntegerField(source='sub_categories.count', read_only=True)
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'image_base64', 
            'is_active', 'created_at', 'subcategories_count'
        ]


# ==================== SUB-CATEGORY SERIALIZER ====================

class SubCategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_image_base64 = serializers.CharField(source='category.image_base64', read_only=True)
    category_id = serializers.IntegerField(source='category.id', read_only=True)
    
    class Meta:
        model = SubCategory
        fields = [
            'id', 'category', 'category_id', 'category_name', 'category_image_base64',
            'name', 'image_base64', 'is_active', 'created_at'
        ]


# ==================== RATE PLAN SERIALIZER ====================

class RatePlanSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_image_base64 = serializers.CharField(source='category.image_base64', read_only=True)
    sub_category_name = serializers.CharField(source='sub_category.name', read_only=True)
    
    class Meta:
        model = RatePlan
        fields = [
            'id', 'category', 'category_name', 'category_image_base64',
            'sub_category', 'sub_category_name',
            'name', 'plan_type', 'price', 'unit', 
            'min_hours', 'description', 'plan_for',
            'is_active', 'created_at'
        ]


# ==================== SERVICE PARTNER SERIALIZER ====================

class ServicePartnerSerializer(serializers.ModelSerializer):
    """Serializer for Service Partner"""
    
    class Meta:
        model = ServicePartner
        fields = [
            'id', 'name', 'partner_type', 'email', 'phone', 
            'address', 'is_active', 'created_at'
        ]


# ==================== BOOKING SERIALIZER ====================

class BookingSerializer(serializers.ModelSerializer):
    """Serializer for Bookings"""
    
    # Status display
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id',
            'service_name', 'plan_name',
            'price', 'gst', 'total_amount',
            'preferred_date', 'preferred_time',
            'customer_name', 'customer_phone', 'customer_email',
            'customer_address', 'special_instructions',
            'status', 'status_display',
            'payment_status', 'payment_status_display',
            'created_at', 'updated_at'
        ]