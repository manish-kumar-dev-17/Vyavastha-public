from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.maintenance_dashboard_view, name='maintenance_dashboard'),
    path('work-orders/<str:ticket_id>/', views.work_order_detail_view, name='work_order_detail'),
    path('history/', views.maintenance_history_view, name='maintenance_history'),
]
