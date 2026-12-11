from django.contrib import admin
from .models import (
    Building,
    CampusLocation,
    InfrastructureAsset,
    IssueTicket,
    IssueImage,
    AIPrediction,
    IssueStatusHistory
)


class IssueImageInline(admin.TabularInline):
    model = IssueImage
    fk_name = 'ticket'
    extra = 1


class AIPredictionInline(admin.StackedInline):
    model = AIPrediction
    fk_name = 'ticket'
    can_delete = False


class IssueStatusHistoryInline(admin.TabularInline):
    model = IssueStatusHistory
    extra = 0
    readonly_fields = ('old_status', 'new_status', 'changed_by', 'remarks', 'timestamp')


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'total_floors', 'created_at')
    search_fields = ('name', 'code')


@admin.register(CampusLocation)
class CampusLocationAdmin(admin.ModelAdmin):
    list_display = ('building', 'floor', 'room_or_area', 'location_type', 'landmark')
    list_filter = ('building', 'location_type')
    search_fields = ('room_or_area', 'landmark')


@admin.register(InfrastructureAsset)
class InfrastructureAssetAdmin(admin.ModelAdmin):
    list_display = ('asset_id', 'name', 'category', 'campus_location', 'status', 'installation_date')
    list_filter = ('category', 'status')
    search_fields = ('asset_id', 'name')


@admin.register(IssueTicket)
class IssueTicketAdmin(admin.ModelAdmin):
    inlines = [IssueImageInline, AIPredictionInline, IssueStatusHistoryInline]
    list_display = (
        'ticket_id',
        'title',
        'category',
        'status',
        'severity',
        'priority_score',
        'building',
        'assigned_department',
        'assigned_staff',
        'created_at'
    )
    list_filter = ('status', 'category', 'severity', 'building', 'assigned_department')
    search_fields = ('ticket_id', 'title', 'description')
    readonly_fields = ('ticket_id', 'created_at', 'updated_at')


@admin.register(AIPrediction)
class AIPredictionAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'predicted_category', 'confidence_score', 'estimated_severity', 'model_version', 'created_at')
    list_filter = ('predicted_category', 'estimated_severity', 'model_version')


@admin.register(IssueImage)
class IssueImageAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'image_type', 'uploaded_by', 'uploaded_at')
    list_filter = ('image_type',)


@admin.register(IssueStatusHistory)
class IssueStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'old_status', 'new_status', 'changed_by', 'timestamp')
    list_filter = ('old_status', 'new_status')
