from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from decimal import Decimal

from accounts.decorators import maintenance_required
from accounts.models import User
from issues.models import IssueTicket, IssueImage, IssueStatusHistory
from notifications.models import Notification
from .models import TicketAssignment, MaintenanceRecord


@login_required
@maintenance_required
def maintenance_dashboard_view(request):
    """
    Technician workbench: work orders assigned to current technician or within their department.
    """
    user_dept = request.user.department

    # Direct assignments or unassigned tickets in their trade department
    assigned_tickets = IssueTicket.objects.filter(
        Q(assigned_staff=request.user) |
        (Q(assigned_department=user_dept) & Q(assigned_staff__isnull=True))
    ).order_by('-priority_score', '-created_at')

    # Metrics
    assigned_count = assigned_tickets.filter(status=IssueTicket.STATUS_ASSIGNED).count()
    in_progress_count = assigned_tickets.filter(status__in=[IssueTicket.STATUS_IN_PROGRESS, IssueTicket.STATUS_ACCEPTED]).count()
    completed_count = assigned_tickets.filter(status__in=[IssueTicket.STATUS_AWAITING_VERIFICATION, IssueTicket.STATUS_RESOLVED]).count()
    reopened_count = assigned_tickets.filter(status=IssueTicket.STATUS_REOPENED).count()

    context = {
        'assigned_tickets': assigned_tickets,
        'assigned_count': assigned_count,
        'in_progress_count': in_progress_count,
        'completed_count': completed_count,
        'reopened_count': reopened_count,
        'user_dept': user_dept,
    }
    return render(request, 'maintenance/dashboard.html', context)


@login_required
@maintenance_required
def work_order_detail_view(request, ticket_id):
    """
    Detailed work order view: accept job, view before evidence, location, asset info,
    and submit after-repair photographic proof with materials/cost record.
    """
    ticket = get_object_or_404(IssueTicket, ticket_id=ticket_id)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'accept':
            # Accept work order
            ticket.status = IssueTicket.STATUS_IN_PROGRESS
            if not ticket.assigned_staff:
                ticket.assigned_staff = request.user
            ticket.save()

            IssueStatusHistory.objects.create(
                ticket=ticket,
                old_status=IssueTicket.STATUS_ASSIGNED,
                new_status=IssueTicket.STATUS_IN_PROGRESS,
                changed_by=request.user,
                remarks=f"Work order accepted by technician {request.user.get_full_name() or request.user.username}. Repair in progress."
            )

            # Notify reporter
            Notification.objects.create(
                recipient=ticket.reporter,
                ticket=ticket,
                title=f"Repair In Progress for {ticket.ticket_id}",
                message=f"Technician {request.user.get_full_name() or request.user.username} has accepted your ticket and started maintenance work.",
                notification_type=Notification.TYPE_STATUS_UPDATE,
                action_url=f"/issues/{ticket.ticket_id}/"
            )

            messages.success(request, f"Work order {ticket.ticket_id} accepted! Status updated to In Progress.")
            return redirect('work_order_detail', ticket_id=ticket.ticket_id)

        elif action == 'complete':
            # Submit after-repair photograph and maintenance record
            action_taken = request.POST.get('action_taken', '').strip()
            materials_used = request.POST.get('materials_used', '').strip()
            cost_str = request.POST.get('cost_incurred', '0').strip()
            hours_str = request.POST.get('time_spent_hours', '1.0').strip()
            after_image_file = request.FILES.get('after_image')

            if not after_image_file:
                messages.error(request, "Photographic proof of repair (After-Repair Photo) is required to mark work completed.")
                return redirect('work_order_detail', ticket_id=ticket.ticket_id)

            from accounts.security import validate_uploaded_image_file
            try:
                validate_uploaded_image_file(after_image_file)
            except ValueError as e:
                messages.error(request, str(e))
                return redirect('work_order_detail', ticket_id=ticket.ticket_id)

            if not action_taken:
                messages.error(request, "Please describe the corrective actions taken.")
                return redirect('work_order_detail', ticket_id=ticket.ticket_id)

            # 1. Save After Image
            after_img = IssueImage.objects.create(
                ticket=ticket,
                image=after_image_file,
                image_type=IssueImage.TYPE_AFTER,
                uploaded_by=request.user,
                caption="After-Repair Resolution Proof"
            )

            # 2. Run Computer Vision Resolution Verification Assistant (Model 4)
            ai_notes = ""
            ai_sim_score = None
            try:
                import sys
                from pathlib import Path
                ai_root = str(Path(__file__).resolve().parent.parent.parent / 'ai_engine')
                if ai_root not in sys.path:
                    sys.path.insert(0, ai_root)
                from inference.verification_assistant import analyze_resolution_evidence

                before_img = ticket.images.filter(image_type=IssueImage.TYPE_BEFORE).first()
                if before_img:
                    verif_ai = analyze_resolution_evidence(before_img.image.path, after_img.image.path)
                    ai_sim_score = verif_ai['similarity_score']
                    ai_notes = "\n".join(verif_ai['observations'])

                    if verif_ai.get('is_suspicious_identical'):
                        messages.warning(request, "AI Quality Warning: Before and After photographs appear virtually identical. Please ensure accurate photographic evidence.")

                    # Pre-populate ResolutionVerification assistance record
                    from maintenance.models import ResolutionVerification
                    ResolutionVerification.objects.update_or_create(
                        ticket=ticket,
                        defaults={
                            'before_image': before_img,
                            'after_image': after_img,
                            'ai_similarity_score': ai_sim_score,
                            'ai_verification_notes': ai_notes,
                            'verification_method': ResolutionVerification.METHOD_HYBRID,
                            'is_approved': False  # Awaits human sign-off
                        }
                    )
            except Exception as cv_err:
                print(f"Verification AI warning: {cv_err}")

            # 3. Save MaintenanceRecord
            cost = Decimal(cost_str) if cost_str else Decimal('0.00')
            hours = Decimal(hours_str) if hours_str else Decimal('1.0')
            start_time = ticket.updated_at or timezone.now()
            completed_time = timezone.now()

            MaintenanceRecord.objects.create(
                ticket=ticket,
                staff=request.user,
                action_taken=action_taken,
                materials_used=materials_used,
                cost_incurred=cost,
                time_spent_hours=hours,
                started_at=start_time,
                completed_at=completed_time,
                notes=request.POST.get('notes', '')
            )

            # 3. Transition ticket status to Awaiting Verification
            old_st = ticket.status
            ticket.status = IssueTicket.STATUS_AWAITING_VERIFICATION
            ticket.save()

            IssueStatusHistory.objects.create(
                ticket=ticket,
                old_status=old_st,
                new_status=IssueTicket.STATUS_AWAITING_VERIFICATION,
                changed_by=request.user,
                remarks=f"Repair completed by {request.user.get_full_name() or request.user.username}. Resolution photograph uploaded. Awaiting closed-loop verification."
            )

            # 4. Notify reporter and admin
            Notification.objects.create(
                recipient=ticket.reporter,
                ticket=ticket,
                title=f"Action Required: Verify Repair for {ticket.ticket_id}",
                message=f"Technician {request.user.get_full_name() or request.user.username} has finished repair work. Please inspect the resolution photograph and verify.",
                notification_type=Notification.TYPE_VERIFICATION,
                action_url=f"/issues/{ticket.ticket_id}/"
            )

            messages.success(request, f"Work order {ticket.ticket_id} submitted for closed-loop verification!")
            return redirect('work_order_detail', ticket_id=ticket.ticket_id)

    records = ticket.maintenance_records.all().order_by('-completed_at')
    context = {
        'ticket': ticket,
        'records': records,
        'before_image': ticket.primary_before_image,
        'after_image': ticket.primary_after_image,
        'is_assigned_to_me': (ticket.assigned_staff == request.user),
    }
    return render(request, 'maintenance/work_order_detail.html', context)


@login_required
@maintenance_required
def maintenance_history_view(request):
    """
    Log of completed repairs and maintenance tasks executed by this technician.
    """
    records = MaintenanceRecord.objects.filter(staff=request.user).order_by('-completed_at')
    return render(request, 'maintenance/history.html', {'records': records})
