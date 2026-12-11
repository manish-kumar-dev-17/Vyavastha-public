from django.contrib import admin
from .models import TicketAssignment, MaintenanceRecord, ResolutionVerification


@admin.register(TicketAssignment)
class TicketAssignmentAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'assigned_by', 'assigned_to', 'sla_deadline', 'is_active', 'assigned_at')
    list_filter = ('is_active', 'assigned_to')
    search_fields = ('ticket__ticket_id', 'assigned_to__username')


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'staff', 'cost_incurred', 'time_spent_hours', 'started_at', 'completed_at')
    list_filter = ('staff',)
    search_fields = ('ticket__ticket_id', 'action_taken')


@admin.register(ResolutionVerification)
class ResolutionVerificationAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'verified_by', 'verification_method', 'is_approved', 'feedback_rating', 'verified_at')
    list_filter = ('is_approved', 'verification_method', 'feedback_rating')
    search_fields = ('ticket__ticket_id', 'feedback_comments')
