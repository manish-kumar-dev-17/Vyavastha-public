from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard_view, name='admin_dashboard'),
    path('assign/<str:ticket_id>/', views.admin_assign_ticket_view, name='admin_assign_ticket'),
    path('export/csv/', views.admin_export_csv_view, name='admin_export_csv'),
    path('ai-settings/', views.admin_ai_model_settings_view, name='admin_ai_settings'),
    path('recurring-analytics/', views.admin_recurring_analytics_view, name='admin_recurring_analytics'),
]
