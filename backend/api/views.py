import os
import sys
from pathlib import Path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from django.db.models import Count

from issues.models import IssueTicket, Building, CampusLocation
from accounts.models import Department, User
from .serializers import (
    IssueTicketSerializer,
    DepartmentSerializer,
    BuildingSerializer,
    CampusLocationSerializer
)

# AI Engine imports
AI_ROOT = str(Path(__file__).resolve().parent.parent.parent / 'ai_engine')
if AI_ROOT not in sys.path:
    sys.path.insert(0, AI_ROOT)
from inference.classifier import predict_category
from inference.severity_engine import calculate_severity_and_priority
from inference.location_validator import validate_inside_college_building


class TicketListCreateAPIView(APIView):
    """
    GET: List tickets according to stakeholder role permissions.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.is_admin_user:
            tickets = IssueTicket.objects.all()
        elif user.is_maintenance_staff:
            tickets = IssueTicket.objects.filter(assigned_staff=user)
        else:
            tickets = IssueTicket.objects.filter(reporter=user)

        serializer = IssueTicketSerializer(tickets.order_by('-created_at')[:50], many=True)
        return Response({'count': len(serializer.data), 'tickets': serializer.data})


class TicketDetailAPIView(APIView):
    """
    GET: Inspect single ticket with full AI inferences and evidence.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, ticket_id):
        ticket = get_object_or_404(IssueTicket, ticket_id=ticket_id)
        if not (request.user.is_admin_user or request.user.is_maintenance_staff):
            if ticket.reporter != request.user:
                return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = IssueTicketSerializer(ticket)
        return Response(serializer.data)


class DepartmentListAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        depts = Department.objects.all()
        serializer = DepartmentSerializer(depts, many=True)
        return Response(serializer.data)


class BuildingListAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        buildings = Building.objects.all()
        serializer = BuildingSerializer(buildings, many=True)
        return Response(serializer.data)


class CampusStatsAPIView(APIView):
    """
    Real-time KPI telemetry endpoint for campus operations.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        tickets = IssueTicket.objects.all()
        total = tickets.count()
        resolved = tickets.filter(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()
        critical = tickets.filter(severity=IssueTicket.SEV_CRITICAL).count()
        open_count = tickets.exclude(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()

        resolution_rate = round((resolved / total * 100), 1) if total > 0 else 100.0

        return Response({
            'total_incidents': total,
            'open_work_orders': open_count,
            'critical_hazards': critical,
            'verified_resolved': resolved,
            'resolution_rate_pct': resolution_rate,
            'buildings_monitored': Building.objects.count(),
            'active_departments': Department.objects.count(),
        })


class AIClassifyAPIView(APIView):
    """
    RESTful AI Inference Endpoint: Upload an image to classify category, estimate severity, and get confidence scores.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'error': 'Image file is required.'}, status=status.HTTP_400_BAD_REQUEST)

        from accounts.security import validate_uploaded_image_file
        try:
            validate_uploaded_image_file(image_file)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            ai_res = predict_category(
                image_file,
                title=request.data.get('title', ''),
                description=request.data.get('description', '')
            )
            sev_res = calculate_severity_and_priority(
                category=ai_res['predicted_category'],
                description=request.data.get('description', ''),
                confidence=ai_res['confidence']
            )

            return Response({
                'predicted_category': ai_res['predicted_category'],
                'confidence': ai_res['confidence'],
                'top_predictions': ai_res['top_predictions'],
                'latency_ms': ai_res['latency_ms'],
                'model_version': ai_res['model_version'],
                'estimated_severity': sev_res['severity'],
                'priority_score': sev_res['priority_score'],
                'sla_hours': sev_res['sla_hours'],
            })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class LocationCheckAPIView(APIView):
    """
    Live Location & Outdoor Scene Validator:
    Checks whether an uploaded photo and complaint text/location belong inside the college building.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        image_file = request.FILES.get('image')
        if image_file:
            from accounts.security import validate_uploaded_image_file
            try:
                validate_uploaded_image_file(image_file)
            except ValueError as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        title = request.data.get('title', '')
        description = request.data.get('description', '')
        room_or_area = request.data.get('room_or_area', '')
        building_id = request.data.get('building')
        user_lat = request.data.get('user_lat')
        user_lng = request.data.get('user_lng')

        building = Building.objects.filter(id=building_id).first() if building_id else Building.objects.first()

        result = validate_inside_college_building(
            image_input=image_file,
            title=title,
            description=description,
            room_or_area=room_or_area,
            building=building,
            user_lat=user_lat,
            user_lng=user_lng
        )
        return Response(result, status=status.HTTP_200_OK)
