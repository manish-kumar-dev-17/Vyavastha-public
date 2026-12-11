from django.core.management.base import BaseCommand
from accounts.models import Department, User
from issues.models import Building, CampusLocation, InfrastructureAsset
import datetime


class Command(BaseCommand):
    help = "Seeds initial campus infrastructure, departments, locations, and demo role accounts."

    def handle(self, *args, **options):
        self.stdout.write("Seeding CampusFix infrastructure and demo accounts...")

        # 1. Departments
        departments_data = [
            {"name": "Electrical & Power Systems", "code": "DEPT-ELEC", "is_maintenance_dept": True, "contact_email": "electrical@campus.edu", "phone": "080-2345671"},
            {"name": "Plumbing & Sanitation", "code": "DEPT-PLUMB", "is_maintenance_dept": True, "contact_email": "plumbing@campus.edu", "phone": "080-2345672"},
            {"name": "Civil & Infrastructure Works", "code": "DEPT-CIVIL", "is_maintenance_dept": True, "contact_email": "civil@campus.edu", "phone": "080-2345673"},
            {"name": "Housekeeping & Cleanliness", "code": "DEPT-CLEAN", "is_maintenance_dept": True, "contact_email": "housekeeping@campus.edu", "phone": "080-2345674"},
            {"name": "Carpentry & Furniture", "code": "DEPT-FURN", "is_maintenance_dept": True, "contact_email": "carpentry@campus.edu", "phone": "080-2345675"},
            {"name": "Computer Science & Engineering", "code": "DEPT-CSE", "is_maintenance_dept": False, "contact_email": "hod.cse@campus.edu", "phone": "080-2345680"},
            {"name": "Artificial Intelligence & Machine Learning", "code": "DEPT-AIML", "is_maintenance_dept": False, "contact_email": "hod.aiml@campus.edu", "phone": "080-2345681"},
            {"name": "Civil Engineering", "code": "DEPT-CE", "is_maintenance_dept": False, "contact_email": "hod.ce@campus.edu", "phone": "080-2345682"},
            {"name": "Robotics and Artificial Intelligence", "code": "DEPT-RAI", "is_maintenance_dept": False, "contact_email": "hod.rai@campus.edu", "phone": "080-2345683"},
            {"name": "Electronics & Communication Engineering", "code": "DEPT-ECE", "is_maintenance_dept": False, "contact_email": "hod.ece@campus.edu", "phone": "080-2345684"},
            {"name": "Information Science & Engineering", "code": "DEPT-ISE", "is_maintenance_dept": False, "contact_email": "hod.ise@campus.edu", "phone": "080-2345685"},
            {"name": "Basic Science & Humanities", "code": "DEPT-BS", "is_maintenance_dept": False, "contact_email": "hod.bs@campus.edu", "phone": "080-2345686"},
        ]

        depts = {}
        for d_info in departments_data:
            dept, _ = Department.objects.get_or_create(
                code=d_info["code"],
                defaults=d_info
            )
            depts[dept.code] = dept
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(depts)} departments."))

        # 2. Buildings (Single Campus Institution: Bangalore Technological Institute)
        buildings_data = [
            {
                "name": "Bangalore Technological Institute",
                "code": "BTI",
                "total_floors": 6,
                "latitude": 12.885490,
                "longitude": 77.699630,
                "description": "CSE, CE, Basic Science, CS, EC, RM, ISE, and AI/ML laboratories and lecture theaters."
            },
        ]

        buildings = {}
        for b_info in buildings_data:
            b, _ = Building.objects.get_or_create(code=b_info["code"], defaults=b_info)
            buildings[b.code] = b
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(buildings)} buildings."))

        # 3. Campus Locations
        bti_building = buildings["BTI"]
        locations_data = [
            {"building": bti_building, "floor": 1, "room_or_area": "AI Lab 101", "location_type": CampusLocation.TYPE_LAB, "landmark": "First floor east wing"},
            {"building": bti_building, "floor": 2, "room_or_area": "Lecture Hall 204", "location_type": CampusLocation.TYPE_CLASSROOM, "landmark": "Near staircase B"},
            {"building": bti_building, "floor": 2, "room_or_area": "Boys Restroom 2B", "location_type": CampusLocation.TYPE_RESTROOM, "landmark": "Behind Seminar Hall"},
            {"building": bti_building, "floor": 0, "room_or_area": "Ground Floor Lobby", "location_type": CampusLocation.TYPE_CORRIDOR, "landmark": "Main Entrance"},
            {"building": bti_building, "floor": 1, "room_or_area": "Digital Reading Hall", "location_type": CampusLocation.TYPE_LIBRARY, "landmark": "Adjacent to Server Room"},
            {"building": bti_building, "floor": 3, "room_or_area": "Hostel Corridor 3rd Floor", "location_type": CampusLocation.TYPE_CORRIDOR, "landmark": "Near Water Station"},
            {"building": bti_building, "floor": 1, "room_or_area": "Hostel Dining Hall", "location_type": CampusLocation.TYPE_CANTEEN, "landmark": "Ground floor annex"},
        ]

        loc_objs = []
        for l_info in locations_data:
            loc, _ = CampusLocation.objects.get_or_create(
                building=l_info["building"],
                floor=l_info["floor"],
                room_or_area=l_info["room_or_area"],
                defaults=l_info
            )
            loc_objs.append(loc)
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(loc_objs)} campus locations."))

        # 4. Infrastructure Assets
        assets_data = [
            {"asset_id": "AST-ELEC-101", "name": "Main Distribution Panel A", "category": "Electrical", "campus_location": loc_objs[0], "status": InfrastructureAsset.STATUS_OPERATIONAL},
            {"asset_id": "AST-PLUMB-201", "name": "Water Cooler Kent UV-4", "category": "Plumbing", "campus_location": loc_objs[5], "status": InfrastructureAsset.STATUS_OPERATIONAL},
            {"asset_id": "AST-FURN-301", "name": "Classroom Dual Desk Set #24", "category": "Furniture", "campus_location": loc_objs[1], "status": InfrastructureAsset.STATUS_OPERATIONAL},
            {"asset_id": "AST-ELEC-102", "name": "Sony 4K Smart Projector", "category": "Electrical", "campus_location": loc_objs[1], "status": InfrastructureAsset.STATUS_OPERATIONAL},
            {"asset_id": "AST-PLUMB-202", "name": "Sensor Tap Basin System #3", "category": "Plumbing", "campus_location": loc_objs[2], "status": InfrastructureAsset.STATUS_OPERATIONAL},
        ]

        for a_info in assets_data:
            InfrastructureAsset.objects.get_or_create(asset_id=a_info["asset_id"], defaults=a_info)
        self.stdout.write(self.style.SUCCESS("Loaded infrastructure assets."))

        # 5. Role Accounts
        # Admin
        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@campusfix.edu",
                "role": User.ROLE_ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "is_verified": True,
                "first_name": "Campus",
                "last_name": "Administrator"
            }
        )
        if created:
            admin_user.set_password("Admin@123")
            admin_user.save()

        # Student
        student_user, created = User.objects.get_or_create(
            username="student1",
            defaults={
                "email": "student1@campusfix.edu",
                "role": User.ROLE_STUDENT,
                "roll_or_staff_id": "1RV21AI045",
                "department": depts["DEPT-CSE"],
                "first_name": "Aarav",
                "last_name": "Sharma",
                "phone_number": "+91-9876543210"
            }
        )
        if created:
            student_user.set_password("Student@123")
            student_user.save()

        # Faculty
        faculty_user, created = User.objects.get_or_create(
            username="faculty1",
            defaults={
                "email": "faculty1@campusfix.edu",
                "role": User.ROLE_FACULTY,
                "roll_or_staff_id": "EMP-FAC-889",
                "department": depts["DEPT-CSE"],
                "first_name": "Dr. Ramesh",
                "last_name": "Kumar",
                "phone_number": "+91-9876543222"
            }
        )
        if created:
            faculty_user.set_password("Faculty@123")
            faculty_user.save()

        # Maintenance Staff 1 (Electrical)
        staff_user1, created = User.objects.get_or_create(
            username="staff_elec",
            defaults={
                "email": "elec.staff@campusfix.edu",
                "role": User.ROLE_MAINTENANCE,
                "roll_or_staff_id": "EMP-MNT-101",
                "department": depts["DEPT-ELEC"],
                "first_name": "Suresh",
                "last_name": "Patil",
                "phone_number": "+91-9876543301"
            }
        )
        if created:
            staff_user1.set_password("Staff@123")
            staff_user1.save()

        # Maintenance Staff 2 (Plumbing)
        staff_user2, created = User.objects.get_or_create(
            username="staff_plumb",
            defaults={
                "email": "plumb.staff@campusfix.edu",
                "role": User.ROLE_MAINTENANCE,
                "roll_or_staff_id": "EMP-MNT-102",
                "department": depts["DEPT-PLUMB"],
                "first_name": "Mahesh",
                "last_name": "Gowda",
                "phone_number": "+91-9876543302"
            }
        )
        if created:
            staff_user2.set_password("Staff@123")
            staff_user2.save()

        self.stdout.write(self.style.SUCCESS("All demo accounts created successfully!"))
        self.stdout.write("Credentials:")
        self.stdout.write("  Admin:       username='admin'       password='Admin@123'")
        self.stdout.write("  Student:     username='student1'    password='Student@123'")
        self.stdout.write("  Faculty:     username='faculty1'    password='Faculty@123'")
        self.stdout.write("  Staff(Elec): username='staff_elec'  password='Staff@123'")
        self.stdout.write("  Staff(Plumb):username='staff_plumb' password='Staff@123'")
