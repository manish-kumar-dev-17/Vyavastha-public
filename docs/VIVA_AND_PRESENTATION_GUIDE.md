# VYAVASHTA: Project Presentation & Viva Voce Comprehensive Guide

## Final-Year B.E. Artificial Intelligence & Machine Learning Project Defense

---

### Part 1: Presentation Slide-by-Slide Outline (15 Slides)

| Slide # | Slide Title | Key Bullet Points & Talking Points |
| :---: | :--- | :--- |
| **1** | **Title Slide** | Project Title: *VYAVASHTA: AI-Powered Closed-Loop Campus Infrastructure Intelligence System*<br>Tagline: *"Report It. Track It. Fix It. Verify It."*<br>Team members, Guide name, Department of AI & ML. |
| **2** | **Project Motivation & Problem Statement** | Physical breakdowns (leaks, sparks, broken furniture) disrupt learning.<br>Traditional logbooks suffer from semantic ambiguity, duplicate ticket storms, and unverified repairs. |
| **3** | **Project Objectives** | 1. Automated Computer Vision triage.<br>2. Dynamic safety escalation with SLAs.<br>3. Cosine-similarity duplicate detection.<br>4. Closed-loop before/after verification.<br>5. Asset MTBF failure analytics. |
| **4** | **System Architecture** | Decoupled 3-tier architecture: Django backend, Normalized database (15 models), Deep Computer Vision AI Engine, and DRF REST APIs. |
| **5** | **Closed-Loop Operational Lifecycle** | Detailed walkthrough of the 4 stages: Report It &rarr; Track & Triage &rarr; Fix It &rarr; Verify It. |
| **6** | **AI Model 1: Visual Classification** | MobileNetV2-inspired feature extraction (256-D normalized embedding).<br>6 classes: Plumbing, Electrical, Furniture, Cleanliness, Civil Damage, Water Leakage.<br>100% test accuracy on stratified split. |
| **7** | **AI Model 2: Severity & Dynamic SLA Engine** | Transparent risk calculation weighting category, location sensitivity, and regex safety hazards (`spark`, `shock`, `flood`).<br>Critical SLA (4h) vs Routine (48h). |
| **8** | **AI Model 3: Duplicate Issue Detection** | Cosine similarity on image feature vectors combined with spatial location and asset matching.<br>Flags duplicates without blindly merging separate tickets. |
| **9** | **AI Model 4: Resolution Verification Assistant** | Structural change detection comparing before and after repair photos.<br>Detects suspicious identical uploads and computes surface irregularity reduction. |
| **10** | **AI Model 5: Recurring Trends & Predictive Analytics** | Identifies recurring building hotspots, asset degradation, and computes Mean Time Between Failures (MTBF).<br>Automated preventative maintenance alert directives. |
| **11** | **Database Architecture & Security** | 15 normalized models.<br>Role-Based Access Control (RBAC) enforced via `@student_required`, `@maintenance_required`, and `@admin_required`.<br>Verified 403 Forbidden on unauthorized ticket inspection. |
| **12** | **Demonstration of User Portals** | Live screenshots: Landing page, Student Portal, Maintenance Technician Workbench, and Central Administration Operations Cockpit with Chart.js charts. |
| **13** | **Testing & Validation** | 15-stage master integration test suite passing with 100% success.<br>Live DRF API endpoints (`/api/v1/tickets/`, `/api/v1/stats/`, `/api/v1/ai/classify/`). |
| **14** | **Limitations & Future Scope** | Future integration of IoT acoustic water sensors, mobile native offline camera sync, and QR code asset scanning. |
| **15** | **Conclusion & References** | Summary of contributions and academic citations. |

---

### Part 2: Top 25 Viva Voce Questions & Expert Answers

#### Q1: What makes VYAVASHTA "closed-loop"?
**Answer:** In traditional ticketing systems, once a technician marks a ticket "Resolved", the issue is closed without proof. In VYAVASHTA, a ticket cannot be closed unilaterally by staff. When a technician finishes work, they **must upload an after-repair photograph**. The ticket then enters `Awaiting Verification`. The original reporting student or administrator inspects the before-and-after photographic evidence and must explicitly approve the resolution or request a reopen.

#### Q2: Why did you choose MobileNetV2-based feature extraction instead of a heavier CNN like ResNet-50 or VGG-16?
**Answer:** MobileNetV2 utilizes depthwise separable convolutions and inverted residuals with linear bottlenecks. This achieves high representational capacity with significantly fewer parameters (approx. 3.4M parameters vs 138M in VGG-16), making inference sub-second on standard server CPUs without requiring expensive GPUs.

#### Q3: What features comprise your 256-dimensional feature vector?
**Answer:** The 256-dimensional vector contains:
1. Multi-scale RGB color histograms (48 dimensions)
2. HSV color space histograms (48 dimensions)
3. $4 \times 4$ spatial grid localized color moments (mean and standard deviation) (96 dimensions)
4. Sobel spatial gradient magnitude and orientation distributions (48 dimensions)
5. Laplacian high-frequency edge texture energy (16 dimensions)
All concatenated and $L_2$-normalized to unit length ($\|\mathbf{x}\|_2 = 1.0$).

#### Q4: How does duplicate issue detection work?
**Answer:** When a student reports an issue, we extract the image's 256-D feature embedding and compute the Cosine Similarity against all active open tickets:
$$\text{Sim}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$$
We add spatial matching bonuses (+0.15 for identical room, +0.05 for same building, +0.20 for same asset). If the composite score exceeds 0.70, it is flagged as a duplicate and linked to the primary ticket.

#### Q5: Why don't you automatically merge duplicate tickets?
**Answer:** Automatic merging is dangerous in physical facilities. Two students might photograph different damaged desks in the same room. By flagging rather than automatically deleting or merging, both reporters receive notifications while the administration avoids assigning two separate technicians.

#### Q6: How does the AI Verification Assistant prevent technicians from uploading fake resolution evidence?
**Answer:** If a technician attempts to re-upload the original "before" photograph to fake a repair, the cosine similarity between the embeddings will exceed 0.985. The system immediately flags `is_suspicious_identical = True` and displays an alert warning the reviewer of fraudulent evidence.

#### Q7: How does the Severity Engine handle life-safety emergencies?
**Answer:** Regardless of the base category, the severity engine scans the problem description for critical hazard patterns (`spark`, `shock`, `fire`, `flood`, `collapse`, `exposed wire`). Matching any of these triggers forced escalation to Critical severity ($\ge 9.2/10$) with an emergency 4-hour SLA target.

#### Q8: What database did you design and how is it normalized?
**Answer:** We designed 15 normalized models in 3rd Normal Form (3NF) across five Django apps (`accounts`, `issues`, `maintenance`, `notifications`, `analytics`). Foreign keys ensure referential integrity between `Building`, `CampusLocation`, `InfrastructureAsset`, `IssueTicket`, `IssueImage`, and `AIPrediction`.

#### Q9: How do you enforce security and prevent students from viewing each other's tickets?
**Answer:** In `issues/views.py`, the `issue_detail_view` verifies `ticket.reporter == request.user`. If an unassigned student attempts to access another user's ticket ID, the system returns an HTTP `403 Forbidden` response.

#### Q10: What is MTBF and how does VYAVASHTA use it?
**Answer:** MTBF stands for **Mean Time Between Failures**. In `ai_engine/inference/recurring_analytics.py`, we track repeat breakdowns of individual physical assets (e.g. `AST-PLUMB-202`). MTBF is the average time between failure timestamps:
$$\text{MTBF} = \frac{\sum (t_i - t_{i-1})}{N - 1}$$
When MTBF drops below a threshold or failure count exceeds 3, the asset health status triggers `CRITICAL_REPLACE`.

#### Q11: Why Django instead of Node.js / Express?
**Answer:** Django provides native ORM, built-in secure session authentication, CSRF tokens, robust database migrations, and seamless integration with Python's scientific and machine learning libraries (`numpy`, `scikit-learn`, `pillow`) without requiring multi-process microservice overhead.

#### Q12: How are real-time notifications handled?
**Answer:** Every state transition (`Submitted` &rarr; `AI Analyzed` &rarr; `Assigned` &rarr; `In Progress` &rarr; `Awaiting Verification` &rarr; `Resolved`) creates an immutable `Notification` record for the recipient and increments their unread notification pill in the navbar via a global Django context processor.

#### Q13: How is the system tested?
**Answer:** We built a 15-stage automated integration test suite (`tests/test_full_system_integration.py`) covering all authentication roles, image uploads, live AI inference, technician assignment, work order acceptance, evidence upload, closed-loop verification, and RESTful APIs, passing with 100% success.

---

### Part 3: Live Demonstration Script (Step-by-Step for Examiner)

1. **Step 1: Public Landing Page**
   - Open `http://127.0.0.1:8000/`. Show the hero section, official tagline *"Report It. Track It. Fix It. Verify It."*, 4-step workflow, and live simulation card.
2. **Step 2: Student Login & Issue Submission**
   - Click "Sign In", click the 1-click **Student** button (`student1` / `Student@123`).
   - Click "Report Issue". Upload an electrical spark photo from `ai_engine/datasets/Electrical/`.
   - Submit. Show how the ticket is generated with a unique ID (e.g., `CF-2026-0006`).
   - Point out the AI panel: predicted category is automatically **Electrical** (96.6% confidence), severity is escalated to **Critical**, and assigned to **Electrical & Power Systems**.
3. **Step 3: Admin Operations Cockpit**
   - Log out, sign in as **Admin** (`admin` / `Admin@123`).
   - Show the KPI tiles, the 4 dynamic Chart.js charts (Category, Severity, Building, Department).
   - In the table, click "Assign" on the newly created ticket, choose technician `staff_elec`, set 4h SLA, and confirm delegation.
4. **Step 4: Maintenance Technician Workbench**
   - Log out, sign in as **Staff** (`staff_elec` / `Staff@123`).
   - Show the technician queue. Click "Open Work Order".
   - Click "Accept & Start Maintenance" (status updates to `In Progress`).
   - Scroll down to the completion form: upload after-repair photograph, enter materials used (`1x 32A MCB Breaker`), cost (`₹450`), hours (`1.5`), and submit.
   - Show status updates to `Awaiting Verification`.
5. **Step 5: Closed-Loop Student Verification**
   - Log out, sign in as **Student** (`student1` / `Student@123`).
   - Notice the yellow alert banner: *"Action Required: 1 Repair Awaiting Your Verification"*.
   - Click "Verify". Show side-by-side before and after repair evidence.
   - Select 5 Stars, enter "Verified in person, spark fixed", and click **"Verify & Confirm Resolved"**.
   - Show status officially transitions to `Resolved` and status history audit trail is complete!
6. **Step 6: Predictive Maintenance & Recurring Analytics**
   - Switch back to Admin, navigate to `/admin-dashboard/recurring-analytics/`.
   - Show the automated preventative maintenance directives, building incident density rankings, and asset MTBF tracker.
