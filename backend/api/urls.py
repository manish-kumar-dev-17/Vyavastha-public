from django.urls import path
from . import views

urlpatterns = [
    path('tickets/', views.TicketListCreateAPIView.as_view(), name='api_tickets_list'),
    path('tickets/<str:ticket_id>/', views.TicketDetailAPIView.as_view(), name='api_ticket_detail'),
    path('departments/', views.DepartmentListAPIView.as_view(), name='api_departments_list'),
    path('buildings/', views.BuildingListAPIView.as_view(), name='api_buildings_list'),
    path('stats/', views.CampusStatsAPIView.as_view(), name='api_campus_stats'),
    path('ai/classify/', views.AIClassifyAPIView.as_view(), name='api_ai_classify'),
    path('ai/check-location/', views.LocationCheckAPIView.as_view(), name='api_ai_check_location'),
]
