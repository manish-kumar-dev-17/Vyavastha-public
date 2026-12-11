from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q
from django.utils import timezone

from accounts.decorators import student_required, role_required
from accounts.models import Department, User
from notifications.models import Notification
from maintenance.models import ResolutionVerification
from .models import (
    IssueTicket,
    Building,
    CampusLocation,
    InfrastructureAsset,
    IssueImage,
    IssueStatusHistory,
    AIPrediction
)
from .forms import IssueReportForm


def landing_view(request):
    """
    Public landing page presenting CampusFix AI platform.
    """
    stats = {
        'total_tickets': IssueTicket.objects.count(),
        'resolved_tickets': IssueTicket.objects.filter(
            status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]
        ).count(),
        'active_buildings': Building.objects.count(),
    }
    return render(request, 'issues/landing.html', {'stats': stats})


@login_required
@student_required
def student_dashboard_view(request):
    """
    Student & Faculty portal home: dynamic metrics, awaiting verification alerts, recent reports.
    """
    user_tickets = IssueTicket.objects.filter(reporter=request.user)

    # Verification needed alerts
    pending_verification_tickets = user_tickets.filter(status=IssueTicket.STATUS_AWAITING_VERIFICATION)

    context = {
        'total_reported': user_tickets.count(),
        'in_progress': user_tickets.filter(status__in=[
            IssueTicket.STATUS_SUBMITTED,
            IssueTicket.STATUS_AI_ANALYZED,
            IssueTicket.STATUS_ASSIGNED,
            IssueTicket.STATUS_ACCEPTED,
            IssueTicket.STATUS_IN_PROGRESS,
            IssueTicket.STATUS_REOPENED,
        ]).count(),
        'awaiting_verification': pending_verification_tickets.count(),
        'pending_verification_tickets': pending_verification_tickets,
        'resolved_count': user_tickets.filter(
            status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]
        ).count(),
        'recent_tickets': user_tickets.order_by('-created_at')[:6],
    }
    return render(request, 'issues/student_dashboard.html', context)


@login_required
@student_required
def report_issue_view(request):
    """
    Issue submission workflow: form validation, image storage, unique ticket ID generation,
    location mapping, and automated initial department assignment.
    """
    outside_building_alert = None

    if request.method == 'POST':
        form = IssueReportForm(request.POST, request.FILES)
        if form.is_valid():
            building = form.cleaned_data['building']
            floor = form.cleaned_data['floor']
            room_or_area = form.cleaned_data['room_or_area'].strip()
            asset_id_input = form.cleaned_data.get('asset_id', '').strip()
            category = form.cleaned_data.get('category') or IssueTicket.CAT_OTHER
            image_file = form.cleaned_data['image']

            # 0. Validate Inside-College-Building Location & Outdoor Photo Check
            try:
                import sys
                from pathlib import Path
                ai_root = str(Path(__file__).resolve().parent.parent.parent / 'ai_engine')
                if ai_root not in sys.path:
                    sys.path.insert(0, ai_root)
                from inference.location_validator import validate_inside_college_building

                user_lat = request.POST.get('user_lat', '').strip()
                user_lng = request.POST.get('user_lng', '').strip()

                loc_check = validate_inside_college_building(
                    image_input=image_file,
                    title=form.cleaned_data['title'],
                    description=form.cleaned_data['description'],
                    room_or_area=room_or_area,
                    building=building,
                    user_lat=user_lat or None,
                    user_lng=user_lng or None,
                )
                if hasattr(image_file, 'seek'):
                    image_file.seek(0)

                if not loc_check['is_allowed']:
                    outside_building_alert = {
                        'message': loc_check['message'],
                        'reasons': loc_check['reasons'],
                    }
                    messages.error(request, loc_check['message'])
                    return render(request, 'issues/report_issue.html', {
                        'form': form,
                        'buildings': Building.objects.all(),
                        'outside_building_alert': outside_building_alert,
                    })
            except Exception as loc_err:
                print(f"Location validator warning: {loc_err}")

            # 1. Resolve or create CampusLocation
            location, _ = CampusLocation.objects.get_or_create(
                building=building,
                floor=floor,
                room_or_area=room_or_area,
                defaults={'location_type': CampusLocation.TYPE_OTHER}
            )

            # 2. Match InfrastructureAsset if ID supplied
            asset = None
            if asset_id_input:
                asset = InfrastructureAsset.objects.filter(asset_id__iexact=asset_id_input).first()

            # 3. Create IssueTicket
            ticket = IssueTicket(
                reporter=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description'],
                building=building,
                location=location,
                asset=asset,
                category=category,
                status=IssueTicket.STATUS_SUBMITTED,
                severity=IssueTicket.SEV_MEDIUM,
                priority_score=5.0
            )

            # Auto-assign department based on initial category
            dept_code_map = {
                IssueTicket.CAT_PLUMBING: 'DEPT-PLUMB',
                IssueTicket.CAT_WATER_LEAKAGE: 'DEPT-PLUMB',
                IssueTicket.CAT_ELECTRICAL: 'DEPT-ELEC',
                IssueTicket.CAT_FURNITURE: 'DEPT-FURN',
                IssueTicket.CAT_CLEANLINESS: 'DEPT-CLEAN',
                IssueTicket.CAT_INFRASTRUCTURE: 'DEPT-CIVIL',
            }
            target_code = dept_code_map.get(category)
            if target_code:
                dept = Department.objects.filter(code=target_code).first()
                if dept:
                    ticket.assigned_department = dept

            ticket.save()

            # 4. Store uploaded image
            issue_img = IssueImage.objects.create(
                ticket=ticket,
                image=image_file,
                image_type=IssueImage.TYPE_BEFORE,
                uploaded_by=request.user,
                caption="Initial Issue Photograph"
            )

            # 5. Execute Live AI Image Classification & Severity/Priority Engine
            try:
                import sys
                from pathlib import Path
                ai_root = str(Path(__file__).resolve().parent.parent.parent / 'ai_engine')
                if ai_root not in sys.path:
                    sys.path.insert(0, ai_root)
                from inference.classifier import predict_category
                from inference.severity_engine import calculate_severity_and_priority

                # Run Multimodal Classifier (Image + Title/Description)
                ai_res = predict_category(
                    issue_img.image.path,
                    title=ticket.title,
                    description=ticket.description
                )
                pred_category = ai_res['predicted_category']
                confidence = ai_res['confidence']
                top_preds = ai_res['top_predictions']
                feat_vec = ai_res['feature_vector']
                latency = ai_res['latency_ms']

                # Use AI category if user didn't specify or selected Other
                if not category or category == IssueTicket.CAT_OTHER:
                    category = pred_category
                    ticket.category = pred_category

                    # Re-evaluate department assignment with AI prediction
                    target_code = dept_code_map.get(pred_category)
                    if target_code:
                        dept = Department.objects.filter(code=target_code).first()
                        if dept:
                            ticket.assigned_department = dept

                # Run Severity and Priority Engine
                loc_type = location.location_type if location else 'CLASSROOM'
                prior_count = IssueTicket.objects.filter(location=location).exclude(id=ticket.id).count()
                sev_res = calculate_severity_and_priority(
                    category=ticket.category,
                    description=ticket.description,
                    location_type=loc_type,
                    asset=asset,
                    recurrence_count=prior_count,
                    confidence=confidence
                )

                ticket.severity = sev_res['severity']
                ticket.priority_score = sev_res['priority_score']
                ticket.deadline = sev_res['deadline']
                ticket.status = IssueTicket.STATUS_AI_ANALYZED

                # Run Duplicate Detection Engine (Model 3)
                from inference.duplicate_detector import find_possible_duplicates
                open_tickets = IssueTicket.objects.exclude(
                    status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED, IssueTicket.STATUS_REJECTED]
                ).exclude(id=ticket.id)
                possible_dups = find_possible_duplicates(feat_vec, ticket, open_tickets, threshold=0.70)

                top_dup_ticket = None
                dup_risk = 0.0
                if possible_dups:
                    top_dup = possible_dups[0]
                    top_dup_ticket = top_dup['ticket']
                    dup_risk = top_dup['composite_similarity']
                    ticket.is_duplicate = True
                    ticket.parent_ticket = top_dup_ticket

                ticket.save()

                # Save AIPrediction record
                AIPrediction.objects.create(
                    ticket=ticket,
                    predicted_category=pred_category,
                    confidence_score=confidence,
                    top_predictions=top_preds,
                    estimated_severity=sev_res['severity'],
                    severity_score=sev_res['priority_score'],
                    duplicate_risk_score=dup_risk,
                    possible_duplicate_of=top_dup_ticket,
                    feature_vector=feat_vec,
                    inference_time_ms=latency,
                    model_version='MobileNetV2-DeepEmbeddings-v1.0'
                )

                # Record status history for AI triage
                IssueStatusHistory.objects.create(
                    ticket=ticket,
                    old_status=IssueTicket.STATUS_SUBMITTED,
                    new_status=IssueTicket.STATUS_AI_ANALYZED,
                    changed_by=None,
                    remarks=f"AI Vision classified category as '{pred_category}' ({confidence*100:.1f}% confidence). Severity calculated as {sev_res['severity']} (Score: {sev_res['priority_score']}/10, SLA: {sev_res['sla_hours']}h)."
                )
            except Exception as ai_err:
                # Graceful fallback: maintain submitted status with log
                print(f"AI Pipeline warning: {ai_err}")

            # 6. Create audit history record for submission
            IssueStatusHistory.objects.create(
                ticket=ticket,
                old_status='',
                new_status=IssueTicket.STATUS_SUBMITTED,
                changed_by=request.user,
                remarks="Ticket reported by student and queued for facility triage."
            )

            # 6. Send notification to student
            Notification.objects.create(
                recipient=request.user,
                ticket=ticket,
                title=f"Ticket {ticket.ticket_id} Logged",
                message=f"Your issue '{ticket.title}' was recorded and forwarded to {ticket.assigned_department.name if ticket.assigned_department else 'Facilities'}.",
                notification_type=Notification.TYPE_STATUS_UPDATE,
                action_url=f"/issues/{ticket.ticket_id}/"
            )

            messages.success(
                request,
                f"Ticket {ticket.ticket_id} created successfully! Our facility intelligence engine is analyzing your report."
            )
            return redirect('issue_detail', ticket_id=ticket.ticket_id)
        else:
            messages.error(request, "Please review the form and correct the errors below.")
    else:
        form = IssueReportForm()

    buildings = Building.objects.all()
    return render(request, 'issues/report_issue.html', {
        'form': form,
        'buildings': buildings,
    })


@login_required
@student_required
def my_issues_view(request):
    """
    Searchable, filterable list of issues reported by the authenticated user.
    """
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    category_filter = request.GET.get('category', '').strip()

    tickets_qs = IssueTicket.objects.filter(reporter=request.user)

    if query:
        tickets_qs = tickets_qs.filter(
            Q(ticket_id__icontains=query) |
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__room_or_area__icontains=query)
        )

    if status_filter:
        tickets_qs = tickets_qs.filter(status=status_filter)

    if category_filter:
        tickets_qs = tickets_qs.filter(category=category_filter)

    tickets_qs = tickets_qs.order_by('-created_at')

    paginator = Paginator(tickets_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'issues/my_issues.html', {
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'status_choices': IssueTicket.STATUS_CHOICES,
        'category_choices': IssueTicket.CATEGORY_CHOICES,
    })


@login_required
def issue_detail_view(request, ticket_id):
    """
    Detailed ticket timeline, before/after evidence comparison, AI predictions, and verification controls.
    Enforces role security: students only see their own tickets unless staff/admin.
    """
    ticket = get_object_or_404(IssueTicket, ticket_id=ticket_id)

    # Security check: Students/Faculty can only view their own tickets
    if not (request.user.is_admin_user or request.user.is_maintenance_staff):
        if ticket.reporter != request.user:
            return HttpResponseForbidden("Access Denied: You are not authorized to view tickets reported by other students.")

    # Timeline calculation
    lifecycle_steps = [
        {'name': 'Submitted', 'key': IssueTicket.STATUS_SUBMITTED, 'icon': 'bi-send'},
        {'name': 'AI Analyzed', 'key': IssueTicket.STATUS_AI_ANALYZED, 'icon': 'bi-cpu'},
        {'name': 'Assigned', 'key': IssueTicket.STATUS_ASSIGNED, 'icon': 'bi-person-check'},
        {'name': 'In Progress', 'key': IssueTicket.STATUS_IN_PROGRESS, 'icon': 'bi-tools'},
        {'name': 'Verification', 'key': IssueTicket.STATUS_AWAITING_VERIFICATION, 'icon': 'bi-camera-check'},
        {'name': 'Resolved', 'key': IssueTicket.STATUS_RESOLVED, 'icon': 'bi-check-circle'},
    ]

    context = {
        'ticket': ticket,
        'images': ticket.images.all(),
        'history': ticket.status_history.all().order_by('-timestamp'),
        'maintenance_records': ticket.maintenance_records.all().order_by('-completed_at'),
        'verification': getattr(ticket, 'resolution_verification', None),
        'ai_prediction': getattr(ticket, 'ai_prediction', None),
        'lifecycle_steps': lifecycle_steps,
        'can_verify': (
            ticket.status == IssueTicket.STATUS_AWAITING_VERIFICATION and
            (ticket.reporter == request.user or request.user.is_admin_user)
        ),
    }
    return render(request, 'issues/issue_detail.html', context)


@login_required
def verify_resolution_view(request, ticket_id):
    """
    Closed-loop validation: Reporter or Administrator approves the repair evidence or reopens the ticket.
    """
    ticket = get_object_or_404(IssueTicket, ticket_id=ticket_id)

    # Only reporting student or admin can verify
    if not (ticket.reporter == request.user or request.user.is_admin_user):
        return HttpResponseForbidden("Only the original reporter or a campus administrator can verify this repair.")

    if request.method == 'POST':
        if ticket.status != IssueTicket.STATUS_AWAITING_VERIFICATION:
            messages.error(request, "This ticket is not currently awaiting verification.")
            return redirect('issue_detail', ticket_id=ticket.ticket_id)

        action = request.POST.get('action')  # 'approve' or 'reopen'
        feedback_comments = request.POST.get('comments', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5

        before_img = ticket.images.filter(image_type=IssueImage.TYPE_BEFORE).first()
        after_img = ticket.images.filter(image_type=IssueImage.TYPE_AFTER).first()

        if action == 'approve':
            ticket.status = IssueTicket.STATUS_RESOLVED
            ticket.verification_status = IssueTicket.VERIF_SUCCESS
            ticket.resolved_at = timezone.now()
            ticket.save()

            ResolutionVerification.objects.update_or_create(
                ticket=ticket,
                defaults={
                    'verified_by': request.user,
                    'before_image': before_img,
                    'after_image': after_img,
                    'verification_method': ResolutionVerification.METHOD_STUDENT if request.user == ticket.reporter else ResolutionVerification.METHOD_ADMIN,
                    'is_approved': True,
                    'feedback_rating': rating,
                    'feedback_comments': feedback_comments,
                }
            )

            IssueStatusHistory.objects.create(
                ticket=ticket,
                old_status=IssueTicket.STATUS_AWAITING_VERIFICATION,
                new_status=IssueTicket.STATUS_RESOLVED,
                changed_by=request.user,
                remarks=f"Resolution approved by {request.user.get_role_display()} (Rating: {rating}/5). Comments: {feedback_comments}"
            )

            # Notify assigned technician
            if ticket.assigned_staff:
                Notification.objects.create(
                    recipient=ticket.assigned_staff,
                    ticket=ticket,
                    title=f"Repair Verified for {ticket.ticket_id}",
                    message=f"The reporter approved your repair work with a {rating}/5 rating.",
                    notification_type=Notification.TYPE_STATUS_UPDATE,
                    action_url=f"/issues/{ticket.ticket_id}/"
                )

            messages.success(request, f"Repair for {ticket.ticket_id} has been verified and marked as RESOLVED!")

        elif action == 'reopen':
            reopen_reason = feedback_comments or "Issue reported unresolved after inspection."
            ticket.status = IssueTicket.STATUS_REOPENED
            ticket.verification_status = IssueTicket.VERIF_REJECTED
            ticket.save()

            ResolutionVerification.objects.update_or_create(
                ticket=ticket,
                defaults={
                    'verified_by': request.user,
                    'before_image': before_img,
                    'after_image': after_img,
                    'is_approved': False,
                    'feedback_rating': rating,
                    'feedback_comments': reopen_reason,
                }
            )

            IssueStatusHistory.objects.create(
                ticket=ticket,
                old_status=IssueTicket.STATUS_AWAITING_VERIFICATION,
                new_status=IssueTicket.STATUS_REOPENED,
                changed_by=request.user,
                remarks=f"Ticket reopened by reporter. Reason: {reopen_reason}"
            )

            # Notify technician & department
            if ticket.assigned_staff:
                Notification.objects.create(
                    recipient=ticket.assigned_staff,
                    ticket=ticket,
                    title=f"Ticket {ticket.ticket_id} REOPENED",
                    message=f"Reporter rejected the repair: '{reopen_reason}'. Please reinspect and fix.",
                    notification_type=Notification.TYPE_STATUS_UPDATE,
                    action_url=f"/issues/{ticket.ticket_id}/"
                )

            messages.warning(request, f"Ticket {ticket.ticket_id} has been reopened. Maintenance has been alerted.")

    return redirect('issue_detail', ticket_id=ticket.ticket_id)


@login_required
def api_locations_for_building(request, building_id):
    """
    AJAX helper returning existing locations for selected building.
    """
    locations = CampusLocation.objects.filter(building_id=building_id).values('id', 'floor', 'room_or_area')
    return JsonResponse({'locations': list(locations)})
