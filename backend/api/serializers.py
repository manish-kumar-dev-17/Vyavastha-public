from rest_framework import serializers
from accounts.models import User, Department
from issues.models import IssueTicket, Building, CampusLocation, InfrastructureAsset, IssueImage, AIPrediction


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'contact_email', 'phone', 'is_maintenance_dept']


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ['id', 'name', 'code', 'total_floors', 'description']


class CampusLocationSerializer(serializers.ModelSerializer):
    building_name = serializers.ReadOnlyField(source='building.name')

    class Meta:
        model = CampusLocation
        fields = ['id', 'building', 'building_name', 'floor', 'room_or_area', 'location_type', 'landmark']


class IssueImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = IssueImage
        fields = ['id', 'image', 'image_type', 'caption', 'uploaded_at']


class AIPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIPrediction
        fields = [
            'predicted_category', 'confidence_score', 'top_predictions',
            'estimated_severity', 'severity_score', 'duplicate_risk_score',
            'inference_time_ms', 'model_version'
        ]


class IssueTicketSerializer(serializers.ModelSerializer):
    reporter_username = serializers.ReadOnlyField(source='reporter.username')
    building_name = serializers.ReadOnlyField(source='building.name')
    location_name = serializers.ReadOnlyField(source='location.room_or_area')
    assigned_department_name = serializers.ReadOnlyField(source='assigned_department.name')
    assigned_staff_name = serializers.ReadOnlyField(source='assigned_staff.get_full_name')
    images = IssueImageSerializer(many=True, read_only=True)
    ai_prediction = AIPredictionSerializer(read_only=True)

    class Meta:
        model = IssueTicket
        fields = [
            'ticket_id', 'title', 'description', 'category', 'status', 'severity',
            'priority_score', 'reporter_username', 'building', 'building_name',
            'location', 'location_name', 'assigned_department_name', 'assigned_staff_name',
            'deadline', 'verification_status', 'is_duplicate', 'created_at',
            'resolved_at', 'images', 'ai_prediction'
        ]
