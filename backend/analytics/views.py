import csv
import json
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.db.models import Count, Avg, F, Q
from django.core.paginator import Paginator

from accounts.decorators import admin_required
from accounts.models import Department, User
from notifications.models import Notification
from issues.models import IssueTicket, Building, CampusLocation, IssueStatusHistory
from maintenance.models import TicketAssignment, MaintenanceRecord
from .models import ModelVersion


@login_required
@admin_required
def admin_dashboard_view(request):
    """
    Central facility administration cockpit with live system KPIs, SLA tracking, and Chart.js analytics.
    """
    tickets = IssueTicket.objects.all()
    now = timezone.now()

    # 1. Core KPIs
    total_tickets = tickets.count()
    open_tickets = tickets.exclude(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED, IssueTicket.STATUS_REJECTED]).count()
    critical_tickets = tickets.filter(severity=IssueTicket.SEV_CRITICAL).count()
    assigned_tickets = tickets.filter(status=IssueTicket.STATUS_ASSIGNED).count()
    in_progress_tickets = tickets.filter(status__in=[IssueTicket.STATUS_IN_PROGRESS, IssueTicket.STATUS_ACCEPTED]).count()
    resolved_tickets = tickets.filter(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()
    reopened_tickets = tickets.filter(status=IssueTicket.STATUS_REOPENED).count()

    # SLA Violations: deadline passed and still unresolved
    sla_violations = tickets.filter(
        deadline__lt=now
    ).exclude(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()

    # Recurring issue locations (locations with more than 1 ticket)
    recurring_locations = CampusLocation.objects.annotate(
        issue_count=Count('issues')
    ).filter(issue_count__gt=1).count()

    # Average Resolution Time (in hours)
    resolved_qs = tickets.filter(resolved_at__isnull=False)
    avg_hours = 0.0
    if resolved_qs.exists():
        total_seconds = sum([(t.resolved_at - t.created_at).total_seconds() for t in resolved_qs])
        avg_hours = round(total_seconds / (resolved_qs.count() * 3600), 1)

    # 2. Chart.js Analytics Data
    # A. Category Distribution
    cat_counts = tickets.values('category').annotate(count=Count('id')).order_by('-count')
    category_chart = {
        'labels': [c['category'] for c in cat_counts] or ['Plumbing', 'Electrical', 'Furniture', 'Cleanliness', 'Civil', 'Water Leakage'],
        'data': [c['count'] for c in cat_counts] or [0, 0, 0, 0, 0, 0],
    }

    # B. Severity Distribution
    sev_counts = tickets.values('severity').annotate(count=Count('id'))
    sev_map = {s['severity']: s['count'] for s in sev_counts}
    severity_chart = {
        'labels': ['Critical', 'High', 'Medium', 'Low'],
        'data': [sev_map.get('Critical', 0), sev_map.get('High', 0), sev_map.get('Medium', 0), sev_map.get('Low', 0)]
    }

    # C. Building Distribution
    bldg_counts = tickets.values('building__name').annotate(count=Count('id')).order_by('-count')[:5]
    building_chart = {
        'labels': [b['building__name'] or 'Unassigned' for b in bldg_counts],
        'data': [b['count'] for b in bldg_counts],
    }

    # D. Department Workload
    dept_counts = tickets.values('assigned_department__name').annotate(count=Count('id')).order_by('-count')
    dept_chart = {
        'labels': [d['assigned_department__name'] or 'Unassigned' for d in dept_counts],
        'data': [d['count'] for d in dept_counts],
    }

    # 3. Filterable Tickets Table
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    dept_filter = request.GET.get('dept', '').strip()

    table_qs = tickets
    if q:
        table_qs = table_qs.filter(
            Q(ticket_id__icontains=q) |
            Q(title__icontains=q) |
            Q(building__name__icontains=q) |
            Q(reporter__username__icontains=q)
        )
    if status_filter:
        table_qs = table_qs.filter(status=status_filter)
    if dept_filter:
        table_qs = table_qs.filter(assigned_department_id=dept_filter)

    table_qs = table_qs.order_by('-created_at')

    paginator = Paginator(table_qs, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    departments = Department.objects.all()
    technicians = User.objects.filter(role=User.ROLE_MAINTENANCE)

    context = {
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'critical_tickets': critical_tickets,
        'assigned_tickets': assigned_tickets,
        'in_progress_tickets': in_progress_tickets,
        'resolved_tickets': resolved_tickets,
        'reopened_tickets': reopened_tickets,
        'sla_violations': sla_violations,
        'recurring_locations': recurring_locations,
        'avg_hours': avg_hours,

        'category_chart_json': json.dumps(category_chart),
        'severity_chart_json': json.dumps(severity_chart),
        'building_chart_json': json.dumps(building_chart),
        'dept_chart_json': json.dumps(dept_chart),

        'page_obj': page_obj,
        'departments': departments,
        'technicians': technicians,
        'q': q,
        'status_filter': status_filter,
        'dept_filter': dept_filter,
        'status_choices': IssueTicket.STATUS_CHOICES,
    }
    return render(request, 'admin_portal/dashboard.html', context)


@login_required
@admin_required
def admin_assign_ticket_view(request, ticket_id):
    """
    Facility admin delegates ticket to department, specific technician, sets SLA deadline and instructions.
    """
    ticket = get_object_or_404(IssueTicket, ticket_id=ticket_id)

    if request.method == 'POST':
        dept_id = request.POST.get('department')
        staff_id = request.POST.get('technician')
        hours_str = request.POST.get('sla_hours', '24')
        instructions = request.POST.get('instructions', '').strip()

        dept = Department.objects.filter(id=dept_id).first() if dept_id else None
        staff = User.objects.filter(id=staff_id, role=User.ROLE_MAINTENANCE).first() if staff_id else None

        old_status = ticket.status
        ticket.assigned_department = dept
        ticket.assigned_staff = staff
        ticket.status = IssueTicket.STATUS_ASSIGNED

        hours = int(hours_str) if hours_str.isdigit() else 24
        ticket.deadline = timezone.now() + timedelta(hours=hours)
        ticket.save()

        # Create TicketAssignment record
        TicketAssignment.objects.create(
            ticket=ticket,
            assigned_by=request.user,
            assigned_to=staff or request.user,
            sla_deadline=ticket.deadline,
            instructions=instructions
        )

        # Audit log
        IssueStatusHistory.objects.create(
            ticket=ticket,
            old_status=old_status,
            new_status=IssueTicket.STATUS_ASSIGNED,
            changed_by=request.user,
            remarks=f"Assigned by Admin to Dept: {dept.name if dept else 'None'}, Technician: {staff.get_full_name() if staff else 'Unassigned'} (SLA: {hours}h). Instructions: {instructions}"
        )

        # Notify technician
        if staff:
            Notification.objects.create(
                recipient=staff,
                ticket=ticket,
                title=f"New Task Assigned: {ticket.ticket_id}",
                message=f"You have been assigned to repair '{ticket.title}' at {ticket.building.name}. Deadline: {ticket.deadline.strftime('%b %d, %H:%M')}",
                notification_type=Notification.TYPE_ASSIGNMENT,
                action_url=f"/maintenance/work-orders/{ticket.ticket_id}/"
            )

        messages.success(request, f"Ticket {ticket.ticket_id} successfully assigned to {staff.get_full_name() if staff else dept.name}!")
        return redirect('admin_dashboard')

    return redirect('admin_dashboard')


@login_required
@admin_required
def admin_export_csv_view(request):
    """
    Exports comprehensive CSV report of all campus infrastructure tickets.
    """
    response = HttpResponse(content_type='text/csv')
    timestamp = timezone.now().strftime('%Y%m%d_%H%M')
    response['Content-Disposition'] = f'attachment; filename="VYAVASHTA_Report_{timestamp}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Ticket ID', 'Title', 'Reporter', 'Reporter Role', 'Building', 'Room/Area',
        'Asset ID', 'Category', 'Severity', 'Priority Score', 'Status',
        'Assigned Department', 'Assigned Technician', 'Created At', 'Deadline', 'Resolved At'
    ])

    tickets = IssueTicket.objects.select_related(
        'reporter', 'building', 'location', 'asset', 'assigned_department', 'assigned_staff'
    ).order_by('-created_at')

    for t in tickets:
        writer.writerow([
            t.ticket_id,
            t.title,
            t.reporter.username,
            t.reporter.get_role_display(),
            t.building.name if t.building else 'N/A',
            t.location.room_or_area if t.location else 'N/A',
            t.asset.asset_id if t.asset else 'N/A',
            t.category,
            t.severity,
            t.priority_score,
            t.status,
            t.assigned_department.name if t.assigned_department else 'Unassigned',
            t.assigned_staff.get_full_name() if t.assigned_staff else 'Unassigned',
            t.created_at.strftime('%Y-%m-%d %H:%M'),
            t.deadline.strftime('%Y-%m-%d %H:%M') if t.deadline else 'N/A',
            t.resolved_at.strftime('%Y-%m-%d %H:%M') if t.resolved_at else 'Unresolved',
        ])

    return response


@login_required
@admin_required
def admin_ai_model_settings_view(request):
    """
    Admin control panel for managing active computer vision weights and accuracy metrics.
    """
    models = ModelVersion.objects.all().order_by('-trained_at')
    return render(request, 'admin_portal/ai_settings.html', {'models': models})


@login_required
@admin_required
def admin_recurring_analytics_view(request):
    """
    Model 5: Historical maintenance trends, recurrent building hotspots,
    asset MTBF degradation, and automated predictive maintenance recommendations.
    """
    import sys
    from pathlib import Path
    ai_root = str(Path(__file__).resolve().parent.parent.parent / 'ai_engine')
    if ai_root not in sys.path:
        sys.path.insert(0, ai_root)
    from inference.recurring_analytics import analyze_campus_failure_trends

    trends = analyze_campus_failure_trends()
    return render(request, 'admin_portal/recurring_analytics.html', {
        'building_stats': trends['building_stats'],
        'asset_health': trends['asset_health'],
        'dept_performance': trends['dept_performance'],
        'recommendations': trends['recommendations'],
    })
