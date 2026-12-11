from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Top-level direct views
from issues import views as issue_views
from maintenance import views as maintenance_views
from analytics import views as analytics_views
from notifications import views as notification_views
from accounts import views as account_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Core Public & Routing URLs
    path('', issue_views.landing_view, name='landing'),
    path('dashboard/', account_views.dashboard_redirect_view, name='dashboard_redirect'),

    # Accounts / Auth
    path('accounts/', include('accounts.urls')),
    path('login/', account_views.login_view, name='login'),
    path('register/', account_views.register_view, name='register'),
    path('logout/', account_views.logout_view, name='logout'),
    path('profile/', account_views.profile_view, name='profile'),

    # Student / Reporter Portal
    path('student/dashboard/', issue_views.student_dashboard_view, name='student_dashboard'),
    path('issues/report/', issue_views.report_issue_view, name='report_issue'),
    path('issues/my/', issue_views.my_issues_view, name='my_issues'),
    path('issues/<str:ticket_id>/', issue_views.issue_detail_view, name='issue_detail'),
    path('issues/<str:ticket_id>/verify/', issue_views.verify_resolution_view, name='verify_resolution'),
    path('api/locations/<int:building_id>/', issue_views.api_locations_for_building, name='api_locations_for_building'),

    # Maintenance Staff Portal
    path('maintenance/', include('maintenance.urls')),

    # Admin Portal & Analytics
    path('admin-dashboard/', include('analytics.urls')),

    # Notifications Inbox
    path('notifications/', notification_views.notifications_list_view, name='notifications_list'),

    # RESTful API Endpoints (Django REST Framework)
    path('api/v1/', include('api.urls')),
]

# Static & Media handling in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
