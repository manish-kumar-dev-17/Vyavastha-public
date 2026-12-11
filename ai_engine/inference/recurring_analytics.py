from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Avg, F, Q
from issues.models import IssueTicket, Building, CampusLocation, InfrastructureAsset
from accounts.models import Department


def analyze_campus_failure_trends():
    """
    Statistical analysis and predictive maintenance modeling for campus infrastructure.
    Identifies recurring building failure hotspots, individual asset degradation,
    and generates automated preventative maintenance recommendations.
    """
    now = timezone.now()
    tickets = IssueTicket.objects.all()

    # 1. Building Failure Frequencies
    building_stats = []
    for bldg in Building.objects.all():
        bldg_tickets = tickets.filter(building=bldg)
        total = bldg_tickets.count()
        critical = bldg_tickets.filter(severity=IssueTicket.SEV_CRITICAL).count()
        open_count = bldg_tickets.exclude(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()

        top_cat = bldg_tickets.values('category').annotate(cat_count=Count('id')).order_by('-cat_count').first()

        building_stats.append({
            'building': bldg,
            'total_incidents': total,
            'critical_count': critical,
            'open_count': open_count,
            'primary_failure_domain': top_cat['category'] if top_cat else 'None',
            'is_high_risk': total >= 2 or critical >= 1
        })

    building_stats.sort(key=lambda x: x['total_incidents'], reverse=True)

    # 2. Asset Failure Frequency & Health Index
    asset_health = []
    for asset in InfrastructureAsset.objects.all():
        asset_tickets = tickets.filter(asset=asset).order_by('created_at')
        count = asset_tickets.count()

        if count > 0:
            # Estimate MTBF (Mean Time Between Failures) if > 1 failure
            mtbf_days = None
            if count > 1:
                times = [t.created_at for t in asset_tickets]
                diffs = [(times[i] - times[i-1]).total_seconds() / 86400.0 for i in range(1, len(times))]
                mtbf_days = round(sum(diffs) / len(diffs), 1)

            health_status = 'STABLE'
            if count >= 3:
                health_status = 'CRITICAL_REPLACE'
            elif count >= 2:
                health_status = 'NEEDS_OVERHAUL'

            asset_health.append({
                'asset': asset,
                'failure_count': count,
                'mtbf_days': mtbf_days,
                'health_status': health_status,
                'latest_ticket': asset_tickets.last(),
            })

    asset_health.sort(key=lambda x: x['failure_count'], reverse=True)

    # 3. Department Performance & Bottlenecks
    dept_performance = []
    for dept in Department.objects.filter(is_maintenance_dept=True):
        dept_tickets = tickets.filter(assigned_department=dept)
        total = dept_tickets.count()
        open_count = dept_tickets.exclude(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()
        sla_breaches = dept_tickets.filter(deadline__lt=now).exclude(status__in=[IssueTicket.STATUS_RESOLVED, IssueTicket.STATUS_CLOSED]).count()

        # Turnaround time
        resolved = dept_tickets.filter(resolved_at__isnull=False)
        avg_turnaround_hrs = 0.0
        if resolved.exists():
            avg_secs = sum([(t.resolved_at - t.created_at).total_seconds() for t in resolved]) / resolved.count()
            avg_turnaround_hrs = round(avg_secs / 3600.0, 1)

        dept_performance.append({
            'department': dept,
            'total_assigned': total,
            'open_workload': open_count,
            'sla_breaches': sla_breaches,
            'avg_turnaround_hrs': avg_turnaround_hrs,
        })

    # 4. Actionable Predictive Maintenance Recommendations
    recommendations = []
    for b in building_stats:
        if b['total_incidents'] >= 2 and b['primary_failure_domain'] != 'None':
            recommendations.append({
                'type': 'BUILDING_HOTSPOT',
                'level': 'HIGH',
                'title': f"Recurrent {b['primary_failure_domain']} failures in {b['building'].name}",
                'recommendation': f"Schedule a building-wide preventive inspection for {b['primary_failure_domain']} infrastructure across {b['building'].name}.",
                'target': b['building'].name
            })

    for a in asset_health:
        if a['failure_count'] >= 2:
            recommendations.append({
                'type': 'ASSET_DEGRADATION',
                'level': 'CRITICAL' if a['failure_count'] >= 3 else 'MEDIUM',
                'title': f"Repeated breakdown of {a['asset'].name} ({a['asset'].asset_id})",
                'recommendation': f"Asset has failed {a['failure_count']} times. Prioritize warranty check or unit replacement.",
                'target': a['asset'].asset_id
            })

    if not recommendations:
        recommendations.append({
            'type': 'GENERAL_MAINTENANCE',
            'level': 'LOW',
            'title': "Routine Preventive Maintenance",
            'recommendation': "Conduct standard monthly visual inspection of campus electrical panels and plumbing shafts.",
            'target': "Campus Infrastructure"
        })

    return {
        'building_stats': building_stats,
        'asset_health': asset_health,
        'dept_performance': dept_performance,
        'recommendations': recommendations,
    }
