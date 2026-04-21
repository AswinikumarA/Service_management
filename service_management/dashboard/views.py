from accounts.models import CustomUser
from .models import Category, SubCategory, RatePlan, ServicePartner
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout as auth_logout
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
import json
import base64
import random
import string
from datetime import datetime

from .models import (
    Category, SubCategory, RatePlan, ServicePartner, 
    Booking, PartnerApplication, CorporatePartnerApplication, Partner
)
from .serializers import (
    CategorySerializer, SubCategorySerializer, RatePlanSerializer,
    BookingSerializer, ServicePartnerSerializer
)

# Get the custom user model
User = get_user_model()


# ==================== HELPER FUNCTIONS ====================

def generate_random_password(length=10):
    """Generate a random password"""
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(random.choice(characters) for _ in range(length))


# ==================== DASHBOARD VIEWS ====================

@login_required
def admin_dashboard(request):
    return render(request, 'dashboard/admin_dashboard.html')


@login_required
def manager_dashboard(request):
    return render(request, 'dashboard/manager_dashboard.html')


# ==================== USER MANAGEMENT VIEWS ====================

@login_required
@staff_member_required 
def manage_users(request):
    """Manage users page - view all system users"""
    users = User.objects.all().order_by('-date_joined')
    
    # Define the variables BEFORE using them in context
    total_users = users.count()
    active_users = users.filter(is_active=True).count()
    admin_users = users.filter(is_superuser=True).count()
    
    # Add these for the statistics boxes in your template
    # Adjust these based on your actual role field
    solo_users = users.filter(role__iexact='solo').count() if hasattr(User, 'role') else 0
    corporate_users = users.filter(role__iexact='corporate').count() if hasattr(User, 'role') else 0
    
    context = {
        'users': users,
        'total_users': total_users,      # Now this is defined
        'active_users': active_users,
        'admin_users': admin_users,
        'solo_users': solo_users,        # For your statistics boxes
        'corporate_users': corporate_users,
    }
    return render(request, 'dashboard/manage_users.html', context)


@login_required
def add_user(request):
    """Add new user page"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        
        if username and email and password:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                is_active=request.POST.get('is_active') == 'on',
                is_staff=request.POST.get('is_staff') == 'on',
                is_superuser=request.POST.get('is_superuser') == 'on'
            )
            messages.success(request, f'User "{username}" created successfully!')
            return redirect('manage_users')
        else:
            messages.error(request, 'Please fill all required fields')
    
    return render(request, 'dashboard/add_user.html')


@login_required
def edit_user(request, user_id):
    """Edit user details"""
    user = get_object_or_404(CustomUser, pk=user_id)
    
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email')
        user.is_active = request.POST.get('is_active') == 'on'
        user.is_staff = request.POST.get('is_staff') == 'on'
        user.is_superuser = request.POST.get('is_superuser') == 'on'
        
        password = request.POST.get('password')
        if password:
            user.set_password(password)
        
        user.save()
        messages.success(request, f'User "{user.username}" updated successfully!')
        return redirect('manage_users')
    
    context = {'user': user}
    return render(request, 'dashboard/edit_user.html', context)


@login_required
def delete_user(request, user_id):
    """Delete user"""
    user = get_object_or_404(CustomUser, pk=user_id)
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User "{username}" deleted successfully!')
        return redirect('manage_users')
    
    context = {'user': user}
    return render(request, 'dashboard/delete_user.html', context)


@login_required
def custom_logout(request):
    """Custom logout view"""
    auth_logout(request)
    return redirect('login')


# ==================== PARTNER APPLICATION VIEWS ====================

@staff_member_required
def partner_applications(request):
    """Display all partner applications (Solo + Corporate)"""
    
    solo_applications = PartnerApplication.objects.all().order_by('-created_at')
    corporate_applications = CorporatePartnerApplication.objects.all().order_by('-created_at')
    
    solo_total = solo_applications.count()
    solo_pending = solo_applications.filter(status='pending').count()
    solo_reviewed = solo_applications.filter(status='reviewed').count()
    solo_approved = solo_applications.filter(status='approved').count()
    solo_rejected = solo_applications.filter(status='rejected').count()
    
    corp_total = corporate_applications.count()
    corp_pending = corporate_applications.filter(status='pending').count()
    corp_reviewed = corporate_applications.filter(status='reviewed').count()
    corp_approved = corporate_applications.filter(status='approved').count()
    corp_rejected = corporate_applications.filter(status='rejected').count()
    
    context = {
        'solo_applications': solo_applications,
        'corporate_applications': corporate_applications,
        'solo_total': solo_total,
        'solo_pending': solo_pending,
        'solo_reviewed': solo_reviewed,
        'solo_approved': solo_approved,
        'solo_rejected': solo_rejected,
        'corp_total': corp_total,
        'corp_pending': corp_pending,
        'corp_reviewed': corp_reviewed,
        'corp_approved': corp_approved,
        'corp_rejected': corp_rejected,
    }
    
    return render(request, 'dashboard/partner_applications.html', context)


@staff_member_required
def update_application_status(request, application_id):
    """Update partner application status and create partner profile on approval"""
    if request.method == 'POST':
        try:
            application_type = request.POST.get('type', 'solo')
            new_status = request.POST.get('status')
            admin_notes = request.POST.get('admin_notes', '')
            
            if application_type == 'solo':
                application = get_object_or_404(PartnerApplication, id=application_id)
            else:
                application = get_object_or_404(CorporatePartnerApplication, id=application_id)
            
            # If approving, create user account and partner profile
            if new_status == 'approved' and application.status != 'approved':
                
                # Get username
                if hasattr(application, 'username') and application.username:
                    username = application.username
                else:
                    username = application.email.split('@')[0] if hasattr(application, 'email') else f"partner_{application.id}"
                
                email = application.email if hasattr(application, 'email') else f"{username}@example.com"
                
                # Get name
                if application_type == 'solo' and hasattr(application, 'full_name'):
                    name = application.full_name
                elif hasattr(application, 'company_name'):
                    name = application.company_name
                else:
                    name = username
                
                # Check if user already exists using CustomUser
                if not CustomUser.objects.filter(username=username).exists():
                    # Create new user
                    user = CustomUser.objects.create(
                        username=username,
                        email=email,
                        is_active=True
                    )
                    
                    # Set first_name if the field exists
                    if hasattr(user, 'first_name') and hasattr(application, 'full_name'):
                        user.first_name = application.full_name.split()[0] if application.full_name else ''
                        user.save()
                    
                    # Set password
                    if hasattr(application, 'password') and application.password:
                        user.password = application.password
                    else:
                        user.set_password(generate_random_password())
                    user.save()
                else:
                    user = CustomUser.objects.get(username=username)
                
                # Create Partner Profile
                partner_data = {
                    'user': user,
                    'partner_type': 'solo' if application_type == 'solo' else 'corporate',
                    'name': name,
                    'email': email,
                    'phone': application.phone if hasattr(application, 'phone') else '',
                    'city': application.city if hasattr(application, 'city') else '',
                    'service_radius': application.service_radius if hasattr(application, 'service_radius') else 10,
                    'status': 'active',
                    'approved_at': timezone.now(),
                    'approved_by': request.user.id if request.user.is_authenticated else None
                }
                
                # Add optional fields
                optional_fields = [
                    'service_category', 'experience', 'skills', 'address',
                    'work_start', 'work_end', 'working_days', 'max_jobs_per_day',
                    'base_charge', 'hourly_rate', 'bank_account_number', 'ifsc_code', 'upi_id'
                ]
                for field in optional_fields:
                    if hasattr(application, field) and getattr(application, field):
                        partner_data[field] = getattr(application, field)
                
                # For corporate partners
                if application_type == 'corporate':
                    if hasattr(application, 'company_name'):
                        partner_data['company_name'] = application.company_name
                    if hasattr(application, 'gst_number'):
                        partner_data['gst_number'] = application.gst_number
                    if hasattr(application, 'company_pan'):
                        partner_data['company_pan'] = application.company_pan
                
                Partner.objects.create(**partner_data)
                
                # Link the application to the partner
                if hasattr(application, 'user'):
                    application.user = user
                
            application.status = new_status
            application.admin_notes = admin_notes
            application.save()
            
            return JsonResponse({'status': 'success', 'message': 'Application updated successfully'})
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})


# ==================== PARTNER MANAGEMENT VIEWS ====================

def service_partner_list(request):
    corporate = ServicePartner.objects.filter(partner_type='corporate')
    solo = ServicePartner.objects.filter(partner_type='solo')
    return render(request, 'employees/service_partners.html', {
        'corporate_partners': corporate,
        'solo_partners': solo
    })


def service_partner_add(request):
    if request.method == 'POST':
        pass
    return render(request, 'employees/add_partner.html')


from .models import CorporatePartnerApplication, Category

def corporate_partners(request):
    """Display all corporate partner applications"""
    # Get all corporate partner applications (not just approved)
    # You can filter if needed: partners = CorporatePartnerApplication.objects.filter(status='approved')
    partners = CorporatePartnerApplication.objects.all().order_by('-created_at')
    
    # Calculate statistics
    total_count = partners.count()
    approved_count = partners.filter(status='approved').count()
    pending_count = partners.filter(status='pending').count()
    rejected_count = partners.filter(status='rejected').count()
    
    context = {
        'partners': partners,
        'total_count': total_count,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count,
        'categories': Category.objects.filter(is_active=True),
    }
    return render(request, 'dashboard/corporate_partners.html', context)

def solo_partners(request):
    """Display all approved solo partners from Partner model"""
    from .models import Partner
    
    # Get solo partners from Partner table
    partners = Partner.objects.filter(
        partner_type='solo',
        status='active'
    ).order_by('-created_at')
    
    # Calculate stats
    total_partners = partners.count()
    active_count = partners.filter(is_available=True).count()
    inactive_count = partners.filter(is_available=False).count()
    available_count = partners.filter(is_available=True).count()
    
    # Debug print
    print(f"Solo partners found: {total_partners}")
    for p in partners:
        print(f"  - ID: {p.id}, Name: {p.name}, Available: {p.is_available}")
    
    context = {
        'partners': partners,
        'total_partners': total_partners,
        'active_count': active_count,
        'inactive_count': inactive_count,
        'available_count': available_count,
    }
    return render(request, 'dashboard/solo_partners.html', context)


# ==================== SERVICE MANAGEMENT VIEWS ====================

@login_required
def services(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add_category':
            name = request.POST.get('category_name')
            is_active = request.POST.get('status') == 'active'
            category = Category.objects.create(name=name, is_active=is_active)
            
            if request.FILES.get('category_image'):
                image_file = request.FILES['category_image']
                category.image_data = image_file.read()
                category.image_name = image_file.name
                category.image_type = image_file.content_type
                category.save()
            
            messages.success(request, f'Category "{name}" added successfully!')
            return redirect('services')
        
        elif action == 'add_subcategory':
            category_id = request.POST.get('category_id')
            sub_name = request.POST.get('sub_name')
            is_active = request.POST.get('is_active') == 'true'
            category = get_object_or_404(Category, id=category_id)
            subcategory = SubCategory.objects.create(
                category=category,
                name=sub_name,
                is_active=is_active
            )
            
            if request.FILES.get('sub_image'):
                image_file = request.FILES['sub_image']
                subcategory.image_data = image_file.read()
                subcategory.image_name = image_file.name
                subcategory.image_type = image_file.content_type
                subcategory.save()
            
            messages.success(request, f'Sub-category "{sub_name}" added successfully!')
            return redirect('services')
        
        elif action == 'edit_category':
            category_id = request.POST.get('category_id')
            category = get_object_or_404(Category, id=category_id)
            category.name = request.POST.get('category_name')
            category.is_active = request.POST.get('status') == 'active'
            
            if request.FILES.get('category_image'):
                image_file = request.FILES['category_image']
                category.image_data = image_file.read()
                category.image_name = image_file.name
                category.image_type = image_file.content_type
            
            category.save()
            messages.success(request, f'Category updated successfully!')
            return redirect('services')
        
        elif action == 'edit_subcategory':
            subcategory_id = request.POST.get('subcategory_id')
            subcategory = get_object_or_404(SubCategory, id=subcategory_id)
            subcategory.category_id = request.POST.get('category_id')
            subcategory.name = request.POST.get('sub_name')
            subcategory.is_active = request.POST.get('is_active') == 'true'
            
            if request.FILES.get('sub_image'):
                image_file = request.FILES['sub_image']
                subcategory.image_data = image_file.read()
                subcategory.image_name = image_file.name
                subcategory.image_type = image_file.content_type
            
            subcategory.save()
            messages.success(request, f'Sub-category updated successfully!')
            return redirect('services')
    
    categories = Category.objects.all().order_by('name')
    subcategories = SubCategory.objects.select_related('category').all().order_by('category__name', 'name')
    
    context = {
        'categories': categories,
        'subcategories': subcategories,
        'total_categories': categories.count(),
        'total_subcategories': subcategories.count(),
        'active_categories': categories.filter(is_active=True).count(),
        'active_subcategories': subcategories.filter(is_active=True).count(),
    }
    return render(request, 'dashboard/services.html', context)


@login_required
def subcategories(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add_subcategory':
            sub_name = request.POST.get('sub_name')
            is_active = request.POST.get('is_active') == 'true'
            subcategory = SubCategory.objects.create(
                category=category,
                name=sub_name,
                is_active=is_active
            )
            
            if request.FILES.get('sub_image'):
                uploaded_file = request.FILES['sub_image']
                subcategory.image_data = uploaded_file.read()
                subcategory.image_name = uploaded_file.name
                subcategory.image_type = uploaded_file.content_type
                subcategory.save()
            
            messages.success(request, f'Sub-category "{sub_name}" added successfully!')
            return redirect('subcategories', category_id=category.id)
    
    subcategories = SubCategory.objects.filter(category=category)
    subcategories_with_images = []
    for sub in subcategories:
        sub_dict = {
            'id': sub.id,
            'name': sub.name,
            'is_active': sub.is_active,
            'category': sub.category,
            'image_base64': None
        }
        if sub.image_data:
            sub_dict['image_base64'] = f"data:{sub.image_type};base64,{base64.b64encode(sub.image_data).decode('utf-8')}"
        subcategories_with_images.append(sub_dict)
    
    context = {
        'category': category,
        'subcategories': subcategories_with_images,
    }
    return render(request, 'dashboard/subcategories.html', context)


@login_required
def toggle_category(request, pk):
    category = get_object_or_404(Category, id=pk)
    category.is_active = not category.is_active
    category.save()
    messages.success(request, f'Category "{category.name}" status updated!')
    return redirect('services')


@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, id=pk)
    category_name = category.name
    category.delete()
    messages.success(request, f'Category "{category_name}" deleted successfully!')
    return redirect('services')


@login_required
def toggle_subcategory(request, pk):
    subcategory = get_object_or_404(SubCategory, id=pk)
    subcategory.is_active = not subcategory.is_active
    subcategory.save()
    messages.success(request, f'Sub-category "{subcategory.name}" status updated!')
    return redirect('services')


@login_required
def delete_subcategory(request, pk):
    subcategory = get_object_or_404(SubCategory, id=pk)
    subcategory_name = subcategory.name
    subcategory.delete()
    messages.success(request, f'Sub-category "{subcategory_name}" deleted successfully!')
    return redirect('services')


# ==================== RATE PLAN MANAGEMENT VIEWS ====================

@login_required
def rate_plans(request):
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            try:
                RatePlan.objects.create(
                    name=request.POST.get('plan_name'),
                    category_id=request.POST.get('category_id'),
                    sub_category_id=request.POST.get('sub_category_id'),
                    plan_type=request.POST.get('plan_type', 'hourly'),
                    price=request.POST.get('base_price'),
                    unit=request.POST.get('price_unit', 'per hour'),
                    min_hours=request.POST.get('min_hours', 1),
                    plan_for=request.POST.get('plan_for', 'both'),
                    description=request.POST.get('description', ''),
                    is_active=request.POST.get('status') == 'active',
                )
                messages.success(request, 'Rate Plan created successfully! ✅')
            except Exception as e:
                messages.error(request, f'Error creating plan: {str(e)}')

        elif action == 'edit':
            try:
                plan = RatePlan.objects.get(pk=request.POST.get('plan_id'))
                plan.name = request.POST.get('plan_name')
                plan.category_id = request.POST.get('category_id')
                plan.sub_category_id = request.POST.get('sub_category_id')
                plan.price = request.POST.get('base_price')
                plan.unit = request.POST.get('price_unit')
                plan.plan_type = request.POST.get('plan_type', 'hourly')
                plan.plan_for = request.POST.get('plan_for', 'both')
                plan.min_hours = request.POST.get('min_hours', 1)
                plan.description = request.POST.get('description', '')
                plan.is_active = request.POST.get('status') == 'active'
                plan.save()
                messages.success(request, 'Rate Plan updated successfully! ✅')
            except Exception as e:
                messages.error(request, f'Error updating plan: {str(e)}')

        return redirect('rate_plans')

    all_plans = RatePlan.objects.select_related('category', 'sub_category').all().order_by('-created_at')
    categories = Category.objects.filter(is_active=True)

    context = {
        'plans': all_plans,
        'categories': categories,
        'total_plans': all_plans.count(),
        'b2b_plans': all_plans.filter(plan_for='b2b').count(),
        'b2c_plans': all_plans.filter(plan_for='b2c').count(),
        'active_plans': all_plans.filter(is_active=True).count(),
    }
    return render(request, 'dashboard/rate_plans.html', context)


@login_required
def edit_rate_plan(request, pk):
    plan = get_object_or_404(RatePlan, pk=pk)
    categories = Category.objects.filter(is_active=True)
    
    if request.method == 'POST':
        try:
            plan.name = request.POST.get('plan_name')
            plan.category_id = request.POST.get('category_id')
            plan.sub_category_id = request.POST.get('sub_category_id')
            plan.price = request.POST.get('base_price')
            plan.unit = request.POST.get('price_unit')
            plan.plan_type = request.POST.get('plan_type', 'hourly')
            plan.plan_for = request.POST.get('plan_for', 'both')
            plan.min_hours = request.POST.get('min_hours', 1)
            plan.description = request.POST.get('description', '')
            plan.is_active = request.POST.get('status') == 'active'
            plan.save()
            messages.success(request, 'Rate Plan updated successfully! ✅')
            return redirect('rate_plans')
        except Exception as e:
            messages.error(request, f'Error updating plan: {str(e)}')
    
    return render(request, 'dashboard/rate_plans_edit.html', {'plan': plan, 'categories': categories})


@login_required
def toggle_plan(request, pk):
    plan = get_object_or_404(RatePlan, pk=pk)
    plan.is_active = not plan.is_active
    plan.save()
    status = "activated" if plan.is_active else "deactivated"
    messages.success(request, f'Plan "{plan.name}" {status} successfully!')
    return redirect('rate_plans')


@login_required
def delete_plan(request, pk):
    plan = get_object_or_404(RatePlan, pk=pk)
    plan_name = plan.name
    plan.delete()
    messages.success(request, f'Plan "{plan_name}" deleted successfully!')
    return redirect('rate_plans')


# ==================== OTHER PAGE VIEWS ====================

@login_required
def applications(request):
    return render(request, 'dashboard/applications.html')


@login_required
def reports(request):
    return render(request, 'dashboard/reports.html')


@login_required
def payments(request):
    return render(request, 'dashboard/payments_billing.html')


@login_required
def access_control(request):
    return render(request, 'dashboard/access_control.html')




@login_required
def notifications(request):
    return render(request, 'dashboard/notifications.html')


@login_required
def profile_settings(request):
    return render(request, 'dashboard/profile_settings.html')


# ==================== BOOKING VIEWS (from shared database) ====================

@login_required
@staff_member_required
def booking_management(request):
    """Booking Management Page"""
    bookings = Booking.objects.all().order_by('-created_at')  # Get all bookings
    
    # Calculate statistics
    total_count = bookings.count()
    pending_count = bookings.filter(status='pending').count()
    assigned_count = bookings.filter(status='assigned').count()
    progress_count = bookings.filter(status='progress').count()
    completed_count = bookings.filter(status='completed').count()
    
    # Get unique services for filter dropdown
    services = Booking.objects.values_list('service_name', flat=True).distinct()
    
    context = {
        'bookings': bookings,
        'total_count': total_count,
        'pending_count': pending_count,
        'assigned_count': assigned_count,
        'progress_count': progress_count,
        'completed_count': completed_count,
        'services': services,
    }
    return render(request, 'dashboard/booking_management.html', context)

@login_required
def booking_list(request):
    bookings = Booking.objects.all().order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'total_bookings': bookings.count(),
        'pending_bookings': bookings.filter(status='pending').count(),
        'confirmed_bookings': bookings.filter(status__in=['confirmed', 'assigned', 'ongoing']).count(),
        'completed_bookings': bookings.filter(status='completed').count(),
        'cancelled_bookings': bookings.filter(status='cancelled').count(),
    }
    return render(request, 'dashboard/bookings.html', context)


@login_required
def booking_detail(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, 'dashboard/booking_detail.html', {'booking': booking})


@login_required
@csrf_exempt
def update_booking_status(request, booking_id):
    if request.method == 'POST':
        try:
            booking = get_object_or_404(Booking, id=booking_id)
            data = json.loads(request.body)
            new_status = data.get('status')
            
            if new_status:
                booking.status = new_status
                booking.save()
                return JsonResponse({'status': 'success', 'message': f'Status updated to {new_status}'})
            return JsonResponse({'status': 'error', 'message': 'No status provided'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)


@login_required
@csrf_exempt
def assign_partner(request, booking_id):
    if request.method == 'POST':
        try:
            booking = get_object_or_404(Booking, id=booking_id)
            data = json.loads(request.body)
            partner_name = data.get('partner_name')
            
            if partner_name:
                booking.assigned_partner_name = partner_name
                booking.status = 'assigned'
                booking.save()
                return JsonResponse({'status': 'success', 'message': f'Partner {partner_name} assigned'})
            return JsonResponse({'status': 'error', 'message': 'No partner name provided'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)


# ==================== API ENDPOINTS ====================

@api_view(['GET'])
def api_categories(request):
    categories = Category.objects.filter(is_active=True)
    serializer = CategorySerializer(categories, many=True)
    return Response({
        'status': 'success',
        'count': categories.count(),
        'categories': serializer.data
    })


@api_view(['GET'])
def api_subcategories(request):
    category_id = request.GET.get('category')
    
    if category_id:
        subcategories = SubCategory.objects.filter(category_id=category_id, is_active=True)
    else:
        subcategories = SubCategory.objects.filter(is_active=True)
    
    serializer = SubCategorySerializer(subcategories, many=True)
    return Response({
        'status': 'success',
        'count': subcategories.count(),
        'subcategories': serializer.data
    })


@api_view(['GET'])
def api_rate_plans(request):
    plan_id = request.GET.get('plan_id')
    sub_category_id = request.GET.get('sub_category')
    
    try:
        if plan_id:
            plan = RatePlan.objects.get(pk=plan_id)
            serializer = RatePlanSerializer(plan)
            return Response({
                'status': 'success',
                'rate_plans': [serializer.data]
            })
        elif sub_category_id:
            rateplans = RatePlan.objects.filter(sub_category_id=sub_category_id, is_active=True)
            serializer = RatePlanSerializer(rateplans, many=True)
            return Response({
                'status': 'success',
                'count': rateplans.count(),
                'rate_plans': serializer.data
            })
        else:
            rateplans = RatePlan.objects.filter(is_active=True)
            serializer = RatePlanSerializer(rateplans, many=True)
            return Response({
                'status': 'success',
                'count': rateplans.count(),
                'rate_plans': serializer.data
            })
    except RatePlan.DoesNotExist:
        return Response({'status': 'error', 'message': 'Plan not found'}, status=404)
    except Exception as e:
        return Response({'status': 'error', 'message': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_dashboard_stats(request):
    total = Booking.objects.count()
    pending = Booking.objects.filter(status='pending').count()
    assigned = Booking.objects.filter(status='assigned').count()
    in_progress = Booking.objects.filter(status='in_progress').count()
    completed = Booking.objects.filter(status='completed').count()
    cancelled = Booking.objects.filter(status='cancelled').count()
    
    today = Booking.objects.filter(preferred_date=datetime.now().date()).count()
    active_partners = ServicePartner.objects.filter(is_active=True).count()
    
    return Response({
        'status': 'success',
        'data': {
            'total': total,
            'pending': pending,
            'assigned': assigned,
            'progress': in_progress,
            'completed': completed,
            'cancelled': cancelled,
            'today': today,
            'active_partners': active_partners
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_bookings(request):
    bookings = Booking.objects.all().order_by('-created_at')
    
    status = request.GET.get('status')
    if status:
        bookings = bookings.filter(status=status)
    
    search = request.GET.get('search')
    if search:
        bookings = bookings.filter(
            Q(booking_id__icontains=search) |
            Q(customer_name__icontains=search) |
            Q(customer_phone__icontains=search)
        )
    
    start_date = request.GET.get('start_date')
    if start_date:
        bookings = bookings.filter(preferred_date__gte=start_date)
    
    end_date = request.GET.get('end_date')
    if end_date:
        bookings = bookings.filter(preferred_date__lte=end_date)
    
    bookings_list = []
    for booking in bookings:
        bookings_list.append({
            'id': booking.booking_id,
            'booking_id': booking.booking_id,
            'customer_name': booking.customer_name,
            'customer_phone': booking.customer_phone,
            'service_name': booking.service_name,
            'booking_date': booking.preferred_date.strftime('%Y-%m-%d') if booking.preferred_date else '',
            'booking_time': booking.preferred_time if booking.preferred_time else '',
            'amount': float(booking.total_amount) if booking.total_amount else 0,
            'status': booking.status,
            'partner_name': booking.assigned_partner_name or '',
            'address': booking.customer_address,
            'payment_status': booking.payment_status,
            'created_at': booking.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    return Response({
        'status': 'success',
        'count': len(bookings_list),
        'bookings': bookings_list
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_booking_detail_api(request, booking_id):
    """API endpoint to get booking details"""
    try:
        from .models import Booking
        
        # Try finding by ID first, then booking_id
        try:
            booking = Booking.objects.get(id=booking_id)
        except (Booking.DoesNotExist, ValueError):
            booking = Booking.objects.get(booking_id=booking_id)
        
        # Use correct field names based on the Booking model
        response_data = {
            'status': 'success',
            'id': booking.booking_id if hasattr(booking, 'booking_id') else booking.id,
            'customer_name': getattr(booking, 'customer_name', 'N/A'),
            'customer_phone': getattr(booking, 'customer_phone', 'N/A'),
            'customer_email': getattr(booking, 'customer_email', ''),
            'service_name': getattr(booking, 'service_name', 'N/A'),
            'sub_service': getattr(booking, 'plan_name', ''), # Map plan_name to sub_service if appropriate
            'booking_date': str(getattr(booking, 'preferred_date', '')),
            'booking_time': getattr(booking, 'preferred_time', ''),
            'total_amount': str(getattr(booking, 'total_amount', '0')),
            'status': getattr(booking, 'status', 'pending'),
            'partner_name': getattr(booking, 'assigned_partner_name', ''),
            'address': getattr(booking, 'customer_address', ''),
        }
        
        return Response(response_data)
        
    except Booking.DoesNotExist:
        return Response({'status': 'error', 'message': 'Booking not found'}, status=404)
    except Exception as e:
        return Response({'status': 'error', 'message': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_partners_api(request):
    partners = ServicePartner.objects.filter(is_active=True)
    partners_list = []
    for partner in partners:
        partners_list.append({
            'id': partner.id,
            'name': partner.name,
            'partner_type': partner.partner_type,
            'phone': partner.phone,
            'email': partner.email,
            'address': partner.address
        })
    return Response({'status': 'success', 'partners': partners_list})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def assign_partner_to_booking_api(request, booking_id):
    try:
        booking = Booking.objects.get(booking_id=booking_id)
        partner_id = request.data.get('partner_id')
        
        if not partner_id:
            return Response({'status': 'error', 'message': 'Partner ID required'}, status=400)
        
        partner = ServicePartner.objects.get(id=partner_id)
        booking.assigned_partner_id = partner.id
        booking.assigned_partner_name = partner.name
        booking.status = 'assigned'
        booking.save()
        
        return Response({
            'status': 'success',
            'message': f'Partner {partner.name} assigned to {booking.booking_id}'
        })
    except Booking.DoesNotExist:
        return Response({'status': 'error', 'message': 'Booking not found'}, status=404)
    except ServicePartner.DoesNotExist:
        return Response({'status': 'error', 'message': 'Partner not found'}, status=404)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_booking_status_api(request, booking_id):
    try:
        booking = Booking.objects.get(booking_id=booking_id)
        new_status = request.data.get('status')
        
        valid_statuses = ['pending', 'assigned', 'in_progress', 'completed', 'cancelled']
        if new_status not in valid_statuses:
            return Response({'status': 'error', 'message': 'Invalid status'}, status=400)
        
        booking.status = new_status
        booking.save()
        
        return Response({
            'status': 'success',
            'message': f'Booking status updated to {new_status}'
        })
    except Booking.DoesNotExist:
        return Response({'status': 'error', 'message': 'Booking not found'}, status=404)