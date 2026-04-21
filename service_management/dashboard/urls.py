from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Dashboard URLs
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manager-dashboard/', views.manager_dashboard, name='manager_dashboard'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),

    # User Management URL - ADD THIS LINE
    path('manage-users/', views.manage_users, name='manage_users'),
    path('add-user/', views.add_user, name='add_user'),
    path('edit-user/<int:user_id>/', views.edit_user, name='edit_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    
    # Services URLs
    path('services/', views.services, name='services'),
    path('subcategories/<int:category_id>/', views.subcategories, name='subcategories'),
    path('toggle-category/<int:pk>/', views.toggle_category, name='toggle_category'),
    path('delete-category/<int:pk>/', views.delete_category, name='delete_category'),
    path('toggle-subcategory/<int:pk>/', views.toggle_subcategory, name='toggle_subcategory'),
    path('delete-subcategory/<int:pk>/', views.delete_subcategory, name='delete_subcategory'),
    
    # Rate Plans URLs
    path('rate_plans/', views.rate_plans, name='rate_plans'),
    path('rate_plans/toggle/<int:pk>/', views.toggle_plan, name='toggle_plan'),
    path('rate_plans/delete/<int:pk>/', views.delete_plan, name='delete_plan'),
    
    # Partners URLs
    path('service-partners/', views.service_partner_list, name='service_partner_list'),
    path('corporate-partners/', views.corporate_partners, name='corporate_partners'),
    path('solo-partners/', views.solo_partners, name='solo_partners'),
    path('service-partner-add/', views.service_partner_add, name='service_partner_add'),
    
    # Other URLs
    path('applications/', views.applications, name='applications'),
    path('reports/', views.reports, name='reports'),
    path('payments/', views.payments, name='payments'),
    path('access-control/', views.access_control, name='access_control'),
    path('booking-management/', views.booking_management, name='booking_management'),
    path('notifications/', views.notifications, name='notifications'),
    path('profile-settings/', views.profile_settings, name='profile_settings'),
    
    # API URLs
    path('api/categories/', views.api_categories, name='api_categories'),
    path('api/subcategories/', views.api_subcategories, name='api_subcategories'),
    path('api/rate-plans/', views.api_rate_plans, name='api_rate_plans'),

    # ... booking application 
    path('bookings/', views.booking_list, name='booking_list'),
    path('bookings/<int:booking_id>/', views.booking_detail, name='booking_detail'),
    path('bookings/<int:booking_id>/update-status/', views.update_booking_status, name='update_booking_status'),
    path('bookings/<int:booking_id>/assign-partner/', views.assign_partner, name='assign_partner'),

      # Booking Management API endpoints
    path('api/stats/', views.get_dashboard_stats, name='dashboard_stats'),
    path('api/bookings/', views.get_all_bookings, name='all_bookings'),
    path('api/bookings/<str:booking_id>/', views.get_booking_detail_api, name='booking_detail_api'),
    path('api/bookings/<str:booking_id>/assign/', views.assign_partner_to_booking_api, name='assign_partner_api'),
    path('api/bookings/<str:booking_id>/status/', views.update_booking_status_api, name='update_status_api'),
    path('api/partners/available/', views.get_available_partners_api, name='available_partners_api'),

     # Partner Applications
    path('partners/applications/', views.partner_applications, name='partner_applications'),
    path('partners/application/<int:application_id>/update/', views.update_application_status, name='update_application_status'),
]