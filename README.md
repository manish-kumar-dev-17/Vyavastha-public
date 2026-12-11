# CampusFix: AI-Powered Closed-Loop Campus Infrastructure Intelligence System

> **Official Tagline:** *"Report It. Track It. Fix It. Verify It."*  
> **Domain:** Artificial Intelligence & Machine Learning, Computer Vision, Smart Campus Maintenance

---

## 1. Project Overview

**CampusFix** is a functional, enterprise-grade, closed-loop infrastructure intelligence system. It empowers students, faculty, facility managers, and technicians to report, triage, repair, and verify physical campus infrastructure failures (Plumbing, Electrical, Furniture, Cleanliness, Civil Damage, and Water Leakage) using Computer Vision and predictive machine learning.

### Core Closed-Loop Lifecycle:
1. **Report It**: Students/faculty upload photographic evidence and campus location.
2. **Track & Triage**: MobileNetV2-based visual classification, dynamic safety severity estimation, and duplicate detection.
3. **Fix It**: Maintenance technicians receive assigned work orders, accept jobs, and upload after-repair photographic proof.
4. **Verify It**: Closed-loop sign-off where students/admins verify repair evidence before officially closing tickets.

---

## 2. Technology Stack

- **Backend**: Python 3.13, Django 5.2, Django REST Framework (DRF)
- **Frontend**: HTML5, Modern CSS (Emerald `#059669` / Deep Navy `#0f172a`), Vanilla JavaScript, Chart.js, Bootstrap 5 Icons
- **Database**: Normalized SQLite (Development) / PostgreSQL (Production)
- **AI/ML Engine**:
  - **Model 1**: Visual Feature Extraction & Deep Classifier (256-dim embeddings)
  - **Model 2**: Multi-Factor Severity & Dynamic SLA Engine
  - **Model 3**: Cosine Similarity Duplicate Detection
  - **Model 4**: Structural Difference Resolution Verification Assistant
  - **Model 5**: Historical Recurring Failure Analytics & Predictive Maintenance
- **Image Storage**: Persistent media storage (`media/issues/%Y/%m/`)

---

## 3. Demo Role Accounts (1-Click Fill on Login Page)

| Role | Username | Password | Purpose & Access |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `Admin@123` | Operations cockpit, technician assignment, SLA tracking, Chart.js analytics |
| **Student** | `student1` | `Student@123` | Report issues, track tickets, verify repairs, request reopening |
| **Faculty** | `faculty1` | `Faculty@123` | Classroom/lab infrastructure reporting, department visibility |
| **Maintenance Staff** | `staff_elec` | `Staff@123` | Electrical trade workbench, accept orders, upload resolution proof |
| **Maintenance Staff** | `staff_plumb` | `Staff@123` | Plumbing & sanitation trade workbench |

---

## 4. Quick Start Guide

### Step 1: Open Terminal in Project Root
```powershell
cd C:\Users\Thanuja\.gemini\antigravity\scratch\CampusFix
```

### Step 2: Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Run Database Migrations & Seed Initial Infrastructure
```powershell
python backend\manage.py migrate
python backend\manage.py seed_campus_data
```

### Step 4: Run Training for AI Classification Model (Optional - Pre-trained weights included)
```powershell
python ai_engine\training\train_classifier.py
```

### Step 5: Start Development Web Server
```powershell
python backend\manage.py runserver
```
Open **`http://127.0.0.1:8000/`** in your browser.

---

## 5. Automated Test Suite Execution

Run the complete test suite verifying all 15 components:
```powershell
# Phase 3 Auth & Role Permissions Tests
python tests\test_phase3_auth.py

# Phase 4 Landing Page & UI Tests
python tests\test_phase4_landing.py

# Phase 5 & 6 Student Portal & Ticket Lifecycle Tests
python tests\test_phase5_6_student_tickets.py

# Phase 7 & 8 AI Classifier & Severity Engine Tests
python tests\test_phase7_8_ai_engine.py

# Phase 9 & 10 Maintenance & Admin Dashboard Tests
python tests\test_phase9_10_maintenance_admin.py

# Phase 11, 12, 13 Advanced AI & Predictive Analytics Tests
python tests\test_phase11_12_13_advanced_ai.py

# MASTER 15-STAGE END-TO-END INTEGRATION TEST SUITE
python tests\test_full_system_integration.py
```

---

## 6. RESTful API Endpoints (DRF)

- `GET  /api/v1/tickets/` &mdash; List tickets (role-filtered)
- `GET  /api/v1/tickets/<ticket_id>/` &mdash; Inspect single ticket with AI inferences
- `GET  /api/v1/departments/` &mdash; Campus department directory
- `GET  /api/v1/buildings/` &mdash; Campus building roster
- `GET  /api/v1/stats/` &mdash; Real-time system KPI metrics
- `POST /api/v1/ai/classify/` &mdash; Live multipart image classification & severity inference

---

## 7. Production Deployment (Render / Railway / VPS)

To deploy a publicly accessible instance on Render:

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/manish-kumar-dev-17/Vyavastha-public)

1. Set `DJANGO_SETTINGS_MODULE=config.settings_prod` in your environment.
2. Provide `DJANGO_SECRET_KEY` and `DATABASE_URL` (PostgreSQL connection string).
3. The included `Procfile` executes:
   ```text
   web: gunicorn --chdir backend config.wsgi:application --bind 0.0.0.0:$PORT --workers 3
   ```
4. Collect static files:
   ```powershell
   python backend\manage.py collectstatic --noinput
   ```

### Deploying on Vercel

The repository includes a Vercel Python function entry point and routing configuration. In Vercel, keep the project root directory set to `.` and add these Production environment variables:

- `DJANGO_SETTINGS_MODULE=config.settings_prod`
- `DJANGO_SECRET_KEY` (a unique, securely generated value)
- `DATABASE_URL` (a persistent PostgreSQL connection string; Vercel's function filesystem is not persistent)

Run database migrations against that PostgreSQL database before using the site:
```sh
python backend/manage.py migrate
```

Do not use the local SQLite database for a deployed Vercel instance; serverless filesystem changes can be discarded between requests.

---

## 8. Academic Project Documentation

- **Full Project Report & SRS**: [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md)
- **IEEE Research Paper Draft**: [`docs/RESEARCH_PAPER.md`](docs/RESEARCH_PAPER.md)
- **Viva Voce Defense & Presentation Guide**: [`docs/VIVA_AND_PRESENTATION_GUIDE.md`](docs/VIVA_AND_PRESENTATION_GUIDE.md)
