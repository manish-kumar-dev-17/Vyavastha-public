# VISVESVARAYA TECHNOLOGICAL UNIVERSITY
**"JNANA SANGAMA", Belagavi – 590018, Karnataka**

## A MINI PROJECT REPORT (COURSE CODE: BAI586)
ON
### "VYAVASTHA: AN AI-POWERED CLOSED-LOOP CAMPUS INFRASTRUCTURE INTELLIGENCE AND COMPLAINT MANAGEMENT SYSTEM (CAMPUSFIX AI)"

*Submitted in partial fulfillment for the award of the degree*  
**BACHELOR OF ENGINEERING**  
IN  
**ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING**

**Submitted by:**
- **MANISH KUMAR** — `1BH24AI022`
- **MOULYA B C** — `1BH24AI026`
- **RAKSHITA KOMAR** — `1BH24AI038`
- **THANUJA D** — `1BH24AI056`

**Under the Guidance of:**  
**Mrs. Sampoorna Bhimshetty**  
*Assistant Professor, Department of AI & ML*

**Department of Artificial Intelligence and Machine Learning**  
**BANGALORE TECHNOLOGICAL INSTITUTE**  
*(NAAC Accredited, An ISO 9001:2015 Certified Institute)*  
Kodathi Village, Varthoor Hobli, Bengaluru East Tq, Bengaluru Urban District,  
Bengaluru, Karnataka – 560035  
**Academic Year: 2026 – 2027**

---

## CERTIFICATE

This is to certify that the Mini Project (BAI586) entitled **"Vyavastha: An AI-Powered Closed-Loop Campus Infrastructure Intelligence and Complaint Management System (CampusFix AI)"**, carried out by **MANISH KUMAR [1BH24AI022]**, **MOULYA B C [1BH24AI026]**, **RAKSHITA KOMAR [1BH24AI038]**, and **THANUJA D [1BH24AI056]**, bonafide students of **Bangalore Technological Institute, Bengaluru**, in partial fulfillment for the award of **Bachelor of Engineering in Artificial Intelligence and Machine Learning** of the **Visvesvaraya Technological University, Belagavi** during the academic year **2026 – 2027**. It is certified that all corrections and suggestions indicated for the Internal Assessment have been incorporated in the report. The mini project report has been approved as it satisfies the academic requirements in respect of the Mini Project (BAI586) prescribed for the said degree.

| | |
| :--- | :--- |
| **Mrs. Sampoorna Bhimshetty** | **Dr. B C Premkumar** |
| Assistant Professor & Mini Project Guide | Professor & Project Coordinator |
| Department of AI & ML | Department of AI & ML |
| **Dr. M. A. Dorairangaswamy** | **Dr. H. S. Nanda** |
| Sr. Professor & HoD, Dept. of AI & ML | Principal, BTI |

**External Viva-Voce Examiners:**  
1. Name: \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_ Signature with Date: \_\_\_\_\_\_\_\_\_\_\_\_\_\_  
2. Name: \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_ Signature with Date: \_\_\_\_\_\_\_\_\_\_\_\_\_\_  

---

## DECLARATION

We, the students of **5th Semester, Third Year, Department of Artificial Intelligence and Machine Learning**, Bangalore Technological Institute, Bengaluru, hereby declare that the Mini Project work (Course Code: **BAI586**) entitled **"Vyavastha: An AI-Powered Closed-Loop Campus Infrastructure Intelligence and Complaint Management System (CampusFix AI)"** embodies the original report of our mini project work carried out under the guidance of **Mrs. Sampoorna Bhimshetty**, Assistant Professor, Department of Artificial Intelligence and Machine Learning, Bangalore Technological Institute, Bengaluru, in partial fulfillment of the requirements for the **Bachelor of Engineering Degree in Artificial Intelligence and Machine Learning** of **Visvesvaraya Technological University, Belagavi**, during the academic year **2026 – 2027**.

We further declare that, to the best of our knowledge and belief, the work reported herein has not been submitted elsewhere in any form for the award of any other degree or diploma.

**Date:** \_\_\_\_\_\_\_\_\_\_\_\_  
**Place:** Bengaluru  

| Student Name | USN | Signature |
| :--- | :--- | :--- |
| MANISH KUMAR | 1BH24AI022 | \_\_\_\_\_\_\_\_\_\_\_\_ |
| MOULYA B C | 1BH24AI026 | \_\_\_\_\_\_\_\_\_\_\_\_ |
| RAKSHITA KOMAR | 1BH24AI038 | \_\_\_\_\_\_\_\_\_\_\_\_ |
| THANUJA D | 1BH24AI056 | \_\_\_\_\_\_\_\_\_\_\_\_ |

---

## ACKNOWLEDGEMENT (i)

Any academic endeavor depends not only on individual effort, but also on the guidance, encouragement, and support of mentors and well-wishers. We take this opportunity to express our sincere gratitude to everyone who supported us throughout this mini project.

We extend our heartfelt gratitude to our Mini Project Guide, **Mrs. Sampoorna Bhimshetty**, Assistant Professor, Department of AI & ML, for her continuous guidance, constructive reviews, and technical insights throughout the execution of **BAI586**.

We express our sincere thanks to **Dr. B. C. Premkumar**, Professor and Department Project Coordinator, Department of AI & ML, for his timely advice and coordination.

We express our immense gratitude to **Dr. M. A. Dorairangaswamy**, Senior Professor, Head of the Department (AI & ML), and Institute Project Coordinator, for his encouragement, rigorous academic feedback, and support.

We are grateful to **Dr. H. S. Nanda**, Principal, Bangalore Technological Institute, for providing a supportive academic atmosphere, and to **Dr. Prabhakara Reddy A**, President, BTI, for providing modern laboratory and computing infrastructure.

Finally, we thank all teaching and non-teaching staff of the Department of Artificial Intelligence and Machine Learning, as well as our parents, guardians, and peers, for their constant encouragement.

- **MANISH KUMAR** (`1BH24AI022`)
- **MOULYA B C** (`1BH24AI026`)
- **RAKSHITA KOMAR** (`1BH24AI038`)
- **THANUJA D** (`1BH24AI056`)

---

## ABSTRACT (ii)

Physical infrastructure maintenance across modern university campuses frequently suffers from unstructured complaint channels, manual department misrouting, duplicate work-order inundation, absence of safety-hazard prioritization, and premature ticket closures lacking verifiable proof. This mini project presents **Vyavastha (CampusFix AI)**, an AI-powered, closed-loop campus infrastructure intelligence and complaint management platform engineered using Python 3.13, Django 5.2, Django REST Framework (DRF), and a normalized 15-model relational database (SQLite for development, PostgreSQL-configured for production).

The system enforces a strict four-stage closed-loop lifecycle—*Report It, Track & Triage, Fix It, and Verify It*—across four role-based portals (*Student, Faculty, Maintenance Staff,* and *Administrator*). Its intelligence layer comprises five modular engines: (1) a 256-dimensional visual feature extractor (RGB/HSV histograms, 4×4 spatial color moments, finite-difference gradient dynamics, and Laplacian edge-roughness histograms) paired with a scikit-learn Multi-Layer Perceptron (`MLPClassifier`) categorizing six facility domains (*Plumbing, Electrical, Furniture, Cleanliness, Infrastructure Damage,* and *Water Leakage*); (2) a weighted multi-factor severity and dynamic Service Level Agreement (SLA) escalation engine incorporating regex-based hazard keyword scanning; (3) a cosine-similarity duplicate detector combining visual embeddings with spatial location and asset metadata; (4) a before-and-after repair verification assistant that flags suspicious identical re-uploads ($\text{similarity} \ge 0.985$) and quantifies surface change; and (5) a statistical recurring-failure and Mean Time Between Failures (MTBF) predictive analytics engine. Through mandatory after-repair photographic evidence and reporter sign-off, Vyavastha bridges automated triage with verifiable maintenance accountability.

---

## VISION AND MISSION OF THE INSTITUTE (iii)

### VISION
To evolve as a Centre of Excellence in Academics, Research and Development with an impact on Technological advancement to the Society.

### MISSION
- **M1:** To provide young prospective engineers with an environment for higher education and research.
- **M2:** To mold students as responsible citizens with an attitude of using their knowledge for technological advancements.
- **M3:** To uplift the downtrodden and improve the quality of life of fellow human beings.

---

## VISION, MISSION & PEOs OF THE PROGRAM (AI & ML) (iv)

### VISION
To enhance the technical knowledge of aspiring minds in the field of AI&ML by imparting good Academics and Research and for meeting the challenges in industry and society.

### MISSION
- **M1:** To establish an efficient academic ecosystem by promoting innovation in advanced concepts like Artificial Intelligence and Machine Learning for addressing global needs.
- **M2:** To nurture future generation of AI&ML engineers with technical expertise, taking societal challenges.
- **M3:** To create an active learning environment that imparts interdisciplinary knowledge, making student excelling the research.

### PROGRAM EDUCATIONAL OBJECTIVES (PEOs)
- **PEO 1:** To demonstrate strong technical expertise in Artificial Intelligence, Machine Learning, Computer Vision, Cloud Computing, and Blockchain Technology, enabling them to design, develop, and implement innovative solutions for real-world challenges.
- **PEO 2:** To develop good foundation in core concepts of Artificial Intelligence and Machine Learning with the attitude to pursue higher education by meeting industry requirements.
- **PEO 3:** To exhibit professional ethics, effective communication, and leadership qualities contributing multidisciplinary excellence in their careers.
- **PEO 4:** To develop technical knowledge and research skills for establishing startups and becoming entrepreneurs.
- **PEO 5:** To address societal, environmental, and global challenges by designing sustainable and efficient AI-based systems which improve quality of life.

---

## PROGRAM OUTCOMES (POs) & PROGRAM SPECIFIC OUTCOMES (PSOs) (v–vi)

### PROGRAM OUTCOMES (POs)
1. **PO1 – Engineering Knowledge:** Apply the knowledge of mathematics, science, engineering fundamentals, and an engineering specialization to the solution of complex engineering problems.
2. **PO2 – Problem Analysis:** Identify, formulate, review research literature, and analyze complex engineering problems reaching substantiated conclusions.
3. **PO3 – Design/Development of Solutions:** Design solutions and system components considering public health, safety, cultural, societal, and environmental needs.
4. **PO4 – Conducting Investigations of Complex Problems:** Use research-based knowledge and methods including design of experiments and data synthesis.
5. **PO5 – Modern Tool Usage:** Select and apply appropriate techniques, resources, and modern IT/ML tools with an understanding of their limitations.
6. **PO6 – The Engineer and Society:** Assess societal, health, safety, legal, and cultural issues relevant to professional engineering practice.
7. **PO7 – Environment and Sustainability:** Understand the impact of professional engineering solutions in societal and environmental contexts.
8. **PO8 – Ethics:** Apply ethical principles and commit to professional ethics, academic honesty, and engineering norms.
9. **PO9 – Individual and Team Work:** Function effectively as an individual and as a member or leader in diverse teams.
10. **PO10 – Communication:** Write effective technical reports, design documentation, and deliver clear project presentations.
11. **PO11 – Project Management and Finance:** Apply engineering and management principles to project planning, task allocation, and budgeting.
12. **PO12 – Life-Long Learning:** Recognize the need for and engage in independent, continuous technological learning.

### PROGRAM SPECIFIC OUTCOMES (PSOs)
- **PSO 1:** Graduates will demonstrate proficiency in AI&ML by applying principles of mathematics, science, and engineering along with technical expertise.
- **PSO 2:** Graduates will be equipped with proficiency in Artificial Intelligence employing AI, Machine Learning, Computer Vision, Cloud Computing, and Blockchain concepts to cater to technical growth.
- **PSO 3:** Graduates will develop proficiency in analytical skills, research, and innovation contributing effectively to industry and socio-economic advancement.

---

## TABLE OF CONTENTS (vii–x)

| Chapter No. | Title | Section Summary |
| :---: | :--- | :--- |
| – | Front Matter | Certificate, Declaration, Acknowledgement, Abstract, Vision/Mission, POs/PSOs, Lists |
| **1** | **INTRODUCTION** | Overview, Problem Statement, Objectives, Motivation, SDG Relevance, Feasibility Study, Work Distribution |
| **2** | **LITERATURE REVIEW** | Review of 10 IEEE Base Papers, Comparative Table (Table 2.1), Identified Research Gaps |
| **3** | **SYSTEM REQUIREMENTS AND ANALYSIS** | Existing vs. Proposed System, Functional & Non-Functional Requirements, Hardware & Software Specs |
| **4** | **SYSTEM ARCHITECTURE AND DESIGN** | Multi-Layer Architecture, Closed-Loop Data Flow, Use Case & Activity Diagrams, 15-Model Schema |
| **5** | **METHODOLOGY AND AI/ML IMPLEMENTATION** | 256-D Visual Extractor, MLP Classifier, Severity/SLA Engine, Cosine Duplicate Detector, CV Verifier, MTBF |
| **6** | **PROJECT PLANNING AND TESTING** | Gantt Chart, 7-Suite Automated Verification Plan, Sample Functional & Edge Test Cases |
| **7** | **RESULTS, DISCUSSION AND LIMITATIONS** | Evaluation Report Metrics, Closed-Loop Portal Outputs, Honest Limitations & Code Audit |
| **8** | **CONCLUSION AND FUTURE SCOPE** | Summary of Outcomes & Prioritized Roadmap (Real Dataset, Transfer Learning, Multimodal NLP, QR) |
| – | **REFERENCES** | 10 IEEE Standard References (`[1]`–`[10]`) |

### List of Figures & Tables
- **Fig. 4.1:** Vyavastha (CampusFix AI) Multi-Layer System Architecture
- **Fig. 4.2:** Closed-Loop Complaint Lifecycle & Data Flow Diagram
- **Fig. 4.3:** Role-Based Use Case Diagram (`Student/Faculty`, `Maintenance`, `Admin`)
- **Fig. 4.4:** Ticket State Transition Activity Diagram
- **Fig. 6.1:** BAI586 Mini Project Execution Gantt Chart
- **Snap 7.1:** Student Portal Dashboard Showing Closed-Loop Verification Alert (`CF-2026-0008`)
- **Table 1.1:** Team Work Distribution Matrix
- **Table 2.1:** Comparative Analysis of 10 IEEE Literature Papers
- **Table 3.1:** Existing System vs. Proposed Vyavastha System
- **Table 3.2:** Verified Hardware and Software Requirements
- **Table 4.1:** 15 Normalized Database Models Across 5 Django Apps
- **Table 6.1:** Automated Test Suites & Sample Verification Matrix
- **Table 7.1:** Model 1 Classification Evaluation Summary (`model_evaluation_report.json`)

---

## CHAPTER 1: INTRODUCTION

### 1.1 Overview
Academic campuses comprise classrooms, specialized computing laboratories, residential hostels, libraries, auditoriums, and utility corridors. Continuous reliability of electrical power, plumbing, furniture, sanitation, and civil structures directly affects student safety and academic continuity. Traditional grievance workflows rely on scattered emails, chat messages, or physical registers where complaints lack photographic context, severity triage, and closure verification.

**Vyavastha (CampusFix AI)** is a web-based, AI-powered closed-loop campus infrastructure intelligence system built with Django 5.2 and Python 3.13. It enforces a four-stage accountability loop: **Report It → Track & Triage → Fix It → Verify It**.

### 1.2 Problem Statement
Existing campus complaint mechanisms suffer from five operational bottlenecks:
1. **Unstructured Reporting & Misrouting:** Text-only complaints omit visual defect cues, causing delays when routed manually to the wrong maintenance trade.
2. **Duplicate Ticket Flooding:** Multiple students independently report the same broken equipment, creating redundant work orders.
3. **Lack of Hazard Escalation:** Urgent safety issues (electrical sparks, exposed wiring, flooding) wait behind minor requests (loose chair, litter).
4. **Unverified & Premature Closures:** Technicians mark issues resolved without photographic evidence or reporter sign-off.
5. **Absence of Asset Degradation Intelligence:** Facilities teams lack automated Mean Time Between Failures (MTBF) metrics to identify chronic building hotspots or failing hardware.

### 1.3 Objectives, Motivation & Methodology
- **Objectives:**
  1. Design a role-secured web portal (`Student`, `Faculty`, `Maintenance Staff`, `Administrator`) with REST API support.
  2. Automate visual defect categorization across six infrastructure categories using 256-D computer vision features and an MLP classifier.
  3. Implement a deterministic, explainable hazard-escalation and Service Level Agreement (SLA) scoring engine (`4h–48h`).
  4. Prevent duplicate maintenance overload via cosine similarity on stored visual embeddings and spatial attributes.
  5. Enforce closed-loop repair validation combining computer vision before/after analysis with mandatory reporter/admin verification.
  6. Compute building hotspots and asset MTBF trends for preventive maintenance planning.
- **Methodology:** Modular Django Model-View-Template (MVT) architecture paired with an isolated `ai_engine/` package containing preprocessing, training, evaluation, and five inference modules.

### 1.4 Sustainable Development Goals (SDG) Relevance
- **SDG 4 (Quality Education):** Minimizes lab/classroom downtime caused by electrical, projector, or furniture failures.
- **SDG 9 (Industry, Innovation, and Infrastructure):** Applies applied computer vision and predictive MTBF analytics to institutional infrastructure.
- **SDG 11 (Sustainable Cities and Communities):** Extends smart-campus governance to safe, responsive facility management.
- **SDG 12 (Responsible Consumption and Production):** Tracks spare-parts cost and prevents premature asset replacement or water/power wastage.

### 1.5 Feasibility Study
- **Technical Feasibility:** Built entirely with open-source, lightweight CPU-friendly Python libraries (Django, DRF, Pillow, NumPy, scikit-learn, joblib), requiring no GPU servers.
- **Operational Feasibility:** Role-tailored dashboards require minimal user training—students submit a photo and room details; technicians click *Accept* and upload *After* proof.
- **Economic Feasibility:** Zero software licensing cost; deployable on free/low-cost cloud tiers (Render/Railway) using SQLite or managed PostgreSQL.

### 1.6 Work Distribution
**Table 1.1: Team Work Distribution Matrix**

| Student Name | USN | Primary Role & Responsibilities |
| :--- | :--- | :--- |
| **Manish Kumar** | `1BH24AI022` | Backend Architecture, Django MVT Controllers (`issues`, `maintenance`), Authentication & RBAC Decorators, REST APIs |
| **Moulya B C** | `1BH24AI026` | AI Feature Extraction (`preprocessor.py`), Model 1 MLP Training & Evaluation Pipeline, Synthetic Dataset Scripting |
| **Rakshita Komar** | `1BH24AI038` | Frontend UI/UX (`campusfix.css`, Bootstrap 5 Templates, Chart.js Dashboards), Notification & Portal Workflows |
| **Thanuja D** | `1BH24AI056` | Severity & SLA Engine, Cosine Duplicate Detector, CV Verification Assistant, MTBF Analytics, Integration Testing & Report |

---

## CHAPTER 2: LITERATURE REVIEW

### 2.1 Review of IEEE Research Literature

**[1] A. Kotian et al., “An Intelligent System for Predictive Maintenance and Automated Troubleshooting in Laboratory Environments,” in *Proc. INSPIRE*, 2025, pp. 659–664, doi: 10.1109/INSPIRE67328.2025.11300558.**  
- *Problem:* Laboratory equipment breakdowns disrupt experiments due to reactive repair cycles.  
- *Methodology:* Sensor/log-driven predictive failure alerts paired with automated troubleshooting workflows.  
- *Limitation:* Tailored to specialized lab setups rather than campus-wide civil, plumbing, electrical, and cleanliness domains.  
- *Relevance to Vyavastha:* Motivates Model 5 asset health tracking (`STABLE`, `NEEDS_OVERHAUL`, `CRITICAL_REPLACE`) and MTBF analytics inside campus labs and buildings.

**[2] R. Yasmin et al., “Combining IoT Deployment and Data Visualization: Experiences Within Campus Maintenance Use-Case,” in *Proc. NOF*, 2018, pp. 101–105, doi: 10.1109/NOF.2018.8598127.**  
- *Problem:* Facility teams lack real-time visibility into campus environmental and infrastructure anomalies.  
- *Methodology:* Deploys campus IoT telemetry feeds linked to centralized visual analytics dashboards.  
- *Limitation:* Hardware IoT sensors require high installation and maintenance budgets across older campus buildings.  
- *Relevance to Vyavastha:* Demonstrates the operational power of visual campus KPIs (adopted via Chart.js in Admin Cockpit) while proving the value of camera-based human-reported sensing without costly hardware rollouts.

**[3] H. Wang et al., “An Intelligent Industrial Visual Monitoring and Maintenance Framework Empowered by Large-Scale Visual and Language Models,” *IEEE Trans. Ind. Cyber-Phys. Syst.*, vol. 2, 2024, pp. 166–175, doi: 10.1109/TICPS.2024.3414292.**  
- *Problem:* Text-only maintenance logs fail to capture physical defect patterns accurately.  
- *Methodology:* Applies large vision-language models for visual inspection, defect localization, and maintenance decision support.  
- *Limitation:* Large foundation VLMs demand heavy GPU compute unsuitable for lightweight campus web servers.  
- *Relevance to Vyavastha:* Inspires visual evidence triage while justifying Vyavastha's lightweight CPU-executable 256-D feature + MLP architecture for sub-second inference.

**[4] X. Yang et al., “Multimodal Large Models for Predictive Maintenance, Workflow Optimization, and Industrial Risk Control,” in *Proc. AIITA*, 2026, doi: 10.1109/AIITA69518.2026.11567057.**  
- *Problem:* Isolated visual or text pipelines miss contextual safety risks during workflow scheduling.  
- *Methodology:* Integrates multimodal visual/textual signals for predictive risk control and work-order routing.  
- *Limitation:* High computational footprint and complex deployment requirements.  
- *Relevance to Vyavastha:* Validates combining image categorization (Model 1) with text hazard keyword scanning and location criticality (Model 2) for risk-aware SLA scheduling.

**[5] D. Nabiyeva et al., “Raspberry Pi–Driven Digital Twin of Optical Sensor Networks for Predictive Maintenance in Smart Campuses,” in *Proc. OPTIMA*, 2025, doi: 10.1109/OPTIMA67660.2025.11380382.**  
- *Problem:* Smart campuses need localized, cost-effective monitoring of recurring facility faults.  
- *Methodology:* Constructs an edge Raspberry Pi optical digital twin tracking degradation trends.  
- *Limitation:* Requires dedicated physical edge nodes per monitored zone.  
- *Relevance to Vyavastha:* Guides asset-level failure history tracking (`InfrastructureAsset`) and building hotspot identification without physical edge hardware dependency.

**[6] Kishor N. et al., “Smart Hostel Management System: An Integrated Platform for Biometric Attendance, Geo-Fencing, and Automated Facility Operations,” in *Proc. ACROSET*, 2026, doi: 10.1109/ACROSET70960.2026.11742463.**  
- *Problem:* Student residential hostels suffer from disconnected complaint logging and manual administration.  
- *Methodology:* Unified portal integrating facility operations, notifications, and role-based workflows.  
- *Limitation:* Lacks automated computer vision categorization and before/after repair verification.  
- *Relevance to Vyavastha:* Informs campus-wide multi-building support (including hostels like *Nalanda Student Residence*) and role-based portal separation.

**[7] D. K. Karuppasamy et al., “Streamlining Hostel Administration through Real Time Event Triggers and Priority Based Complaint Sorting Algorithm with React Native and AWS Integration,” in *Proc. AIMLA*, 2025, doi: 10.1109/AIMLA63829.2025.11040367.**  
- *Problem:* Standard first-in-first-out complaint queues delay urgent student grievances.  
- *Methodology:* Event-driven real-time alerts paired with priority-based complaint sorting.  
- *Limitation:* Priority assignment lacks visual defect validation and duplicate image filtering.  
- *Relevance to Vyavastha:* Directly parallels `Notification` event triggers on status changes and `-priority_score` sorting in the Technician Workbench.

**[8] Dr. Binju Saju et al., “An NLP-Based Chatbot System for Automated Grievance Classification and Management,” in *Proc. ICIMRBE*, 2026, doi: 10.1109/ICIMRBE70745.2026.11709984.**  
- *Problem:* Students struggle to select appropriate categories in complex institutional portals.  
- *Methodology:* Uses NLP grievance classification to route complaints automatically to the right office.  
- *Limitation:* Relies exclusively on user text; cannot detect fake closures or visual severity.  
- *Relevance to Vyavastha:* Highlights the complementary value of automated classification (implemented visually in Vyavastha, with multimodal TF-IDF identified as future work).

**[9] K. S. N. Gowtham et al., “A Machine Learning Integrated Framework for Automated Civic Complaint Validation and Prioritization in Smart City Governance,” in *Proc. ICSSAS*, 2026, doi: 10.1109/ICSSAS68835.2026.11559493.**  
- *Problem:* Public infrastructure portals are flooded with invalid, duplicate, and unprioritized civic complaints.  
- *Methodology:* ML-based validation, deduplication, and priority scoring before dispatching field crews.  
- *Limitation:* Civic scale omits asset-level MTBF tracking and closed-loop reporter sign-off.  
- *Relevance to Vyavastha:* Strongly reinforces Model 3 cosine-similarity duplicate detection and Model 2 automated triage before technician dispatch.

**[10] E. Esmaeeli et al., “Managing Maintenance Backlogs: An Integrated Multi-Criteria Decision-Making and Optimization Approach,” *IEEE Access*, vol. 13, 2025, doi: 10.1109/ACCESS.2025.3572411.**  
- *Problem:* Limited technician teams struggle to schedule growing maintenance backlogs optimally.  
- *Methodology:* Multi-criteria decision-making (MCDM) scoring weighing risk, asset criticality, and turnaround impact.  
- *Limitation:* Mathematical optimization lacks integrated photo evidence verification.  
- *Relevance to Vyavastha:* Directly inspires Model 2's multi-factor severity equation combining category risk, location sensitivity, asset criticality, recurrence count, and safety keywords.

### 2.2 Comparative Literature Table
**Table 2.1: Comparative Analysis of Reviewed Literature vs. Vyavastha (CampusFix AI)**

| Ref | Domain | Core Technique | Duplicate Check | Closed-Loop Photo Verify | MTBF / Hotspots |
| :---: | :--- | :--- | :---: | :---: | :---: |
| `[1]` | Lab Maintenance | Predictive alerts & troubleshooting | No | No | Partial |
| `[2]` | Campus IoT | Sensor telemetry + dashboards | No | No | No |
| `[3]` | Industrial Vision | Large Vision-Language Models | No | Visual only | No |
| `[4]` | Industrial Risk | Multimodal large models | No | No | Partial |
| `[5]` | Smart Campus | Raspberry Pi optical digital twin | No | No | Partial |
| `[6]` | Hostel Ops | Role portal + attendance/facility | No | No | No |
| `[7]` | Hostel Complaints | Real-time triggers + priority sort | No | No | No |
| `[8]` | Grievance Portal | NLP chatbot text classification | No | No | No |
| `[9]` | Smart City | ML validation & prioritization | Yes | No | No |
| `[10]` | Backlog Mgmt | Multi-criteria decision scoring | No | No | Backlog KPI |
| **Ours** | **Smart Campus** | **256-D CV + MLP + Multi-Factor SLA** | **Yes (Cosine)** | **Yes (CV + Human)** | **Yes (MTBF)** |

### 2.3 Identified Research Gaps
1. Existing systems separate reporting from verifiable closure—very few enforce **before/after computer vision anti-fraud checks plus mandatory reporter approval**.
2. Most academic grievance classifiers are either text-only or heavy GPU VLMs; lightweight CPU-executable visual classifiers tailored to campus infrastructure are scarce.
3. Campus asset degradation (MTBF) and duplicate photo filtering are rarely unified in a single open-source Django system.

---

## CHAPTER 3: SYSTEM REQUIREMENTS AND ANALYSIS

### 3.1 Existing vs. Proposed System
**Table 3.1: Functional Comparison**

| Feature / Dimension | Existing Manual / Generic Helpdesk | Proposed Vyavastha (CampusFix AI) |
| :--- | :--- | :--- |
| Issue Submission | Text-only or optional attachment | Mandatory Before-Photo (max 10 MB) + Building/Floor/Room + Asset ID |
| Auto-Categorization | Manual admin reading | Automated 256-D CV + `MLPClassifier` across 6 domains + dept routing |
| Severity & SLA | Static or ignored | Multi-factor score (1–10) + regex hazard escalation + 4h/12h/24h/48h SLA |
| Duplicate Control | None | Cosine similarity ($\ge 0.70$) + room/asset weighting linking `parent_ticket` |
| Repair Closure | Technician self-closes | Mandatory After-Photo + CV similarity check ($\ge 0.985$) + Student/Admin approval |
| Auditability | Editable logs | Immutable `IssueStatusHistory` + `MaintenanceRecord` + `AIPrediction` |

### 3.2 Software & Hardware Requirements
**Table 3.2: System Requirements (Verified Against `requirements.txt` & `runtime.txt`)**

| Category | Specification |
| :--- | :--- |
| **Runtime & Framework** | Python `3.13.1`, Django `>=5.0,<6.0` (Django 5.2), Django REST Framework `>=3.15.0` |
| **AI/ML & Vision Libraries** | `scikit-learn>=1.4.0`, `numpy>=1.26.0`, `pillow>=10.0.0`, `joblib`, `pandas>=2.2.0`, `opencv-python-headless>=4.9.0` *(note: active vision pipeline uses Pillow + NumPy)* |
| **Database & Deployment** | SQLite 3 (Development), PostgreSQL (`settings_prod.py`), Gunicorn (`Procfile`), `python-dotenv>=1.0.0` |
| **Frontend Stack** | HTML5 Templates, Custom CSS (`campusfix.css`), Bootstrap 5.3.3 & Icons (CDN), Chart.js, Vanilla JS |
| **Hardware (Dev/Server)** | x64 Processor (Intel i3/Ryzen 3 or higher; no GPU required), 4 GB+ RAM, 500 MB free disk space |

---

## CHAPTER 4: SYSTEM ARCHITECTURE AND DESIGN

### 4.1 Overall Multi-Layer Architecture
Vyavastha follows a modular **4-Layer Architecture**:
1. **Presentation Layer:** Responsive Django Templates (`frontend/templates/`) using Bootstrap 5 and custom Emerald/Navy CSS (`campusfix.css`), with live image preview and Chart.js analytics.
2. **Application & RBAC Layer:** Six Django apps (`accounts`, `issues`, `maintenance`, `notifications`, `analytics`, `api`) protected by role decorators (`@student_required`, `@maintenance_required`, `@admin_required`) and Django CSRF/session authentication.
3. **AI/ML Intelligence Layer (`ai_engine/`):** In-process Python modules for 256-D feature extraction, MLP category prediction (cached in memory via `_LOADED_MODEL_ARTIFACT`), severity/SLA calculation, duplicate detection, before/after verification, and MTBF analytics.
4. **Persistence Layer:** 15 normalized relational tables in `db.sqlite3` (or PostgreSQL in production) plus local persistent media storage (`media/issues/%Y/%m/`).

### 4.2 Database Design (15 Normalized Models)
**Table 4.1: Normalized Relational Database Schema**

| Django App | Model Names | Purpose |
| :--- | :--- | :--- |
| **`accounts` (3)** | `Department`, `User` (`AbstractUser`), `UserProfile` | Role definitions (`STUDENT`, `FACULTY`, `MAINTENANCE`, `ADMIN`), department mapping, profile preferences |
| **`issues` (7)** | `Building`, `CampusLocation`, `InfrastructureAsset`, `IssueTicket`, `IssueImage`, `AIPrediction`, `IssueStatusHistory` | Campus spatial hierarchy, `CF-YYYY-NNNN` tickets, before/after media, 256-D vectors, immutable audit logs |
| **`maintenance` (3)** | `TicketAssignment`, `MaintenanceRecord`, `ResolutionVerification` | Admin staff delegation, spare parts/cost/hours logs, closed-loop ratings & CV notes |
| **`notifications` (1)** | `Notification` | Stakeholder alerts for updates, assignments, verification requests |
| **`analytics` (1)** | `ModelVersion` | ML model registry tracking weights path, version tag, and evaluation scores |

---

## CHAPTER 5: METHODOLOGY AND AI/ML IMPLEMENTATION

### 5.1 Model 1: 256-D Visual Feature Extractor & MLP Classifier
- **Preprocessing (`ai_engine/preprocessing/preprocessor.py`):** Every uploaded image is converted to `RGB` and resized to `224×224` using bilinear resampling. A **256-dimensional L2-normalized vector** ($\|\mathbf{x}\|_2 = 1.0$) is extracted from five complementary visual descriptors:
  1. **RGB Color Histograms (48 dims):** 16 bins × 3 channels.
  2. **HSV Color Histograms (48 dims):** 16 bins × 3 channels (`img.convert('HSV')`).
  3. **4×4 Spatial Grid Color Moments (96 dims):** 16 cells (56×56 px) × (3 RGB means + 3 RGB standard deviations).
  4. **Gradient & Edge Dynamics (36 dims):** Finite differences $dx, dy$ on grayscale luminance; 32-bin gradient magnitude histogram $\sqrt{dx^2+dy^2}$ plus mean and standard deviation of $|dx|$ and $|dy|$.
  5. **Laplacian Texture Roughness (12 dims):** High-frequency edge response via `ImageFilter.FIND_EDGES` binned into 12 histogram buckets.
  6. **Zero-Padding & Normalization:** Padded from 240 to 256 elements and divided by its Euclidean L2 norm.
- **Neural Classifier (`ai_engine/training/train_classifier.py`):** Trains a scikit-learn `MLPClassifier` (`256 → 128 → 64 → 6` classes, ReLU activation, Adam solver, $\alpha = 0.0001$, early stopping) and persists it to `ai_engine/models/mobilenet_issue_classifier.joblib`. *(Technical Accuracy Note: Although metadata strings in configuration/UI mention "MobileNetV2", no TensorFlow/PyTorch CNN weights are loaded; classification runs strictly on this lightweight CPU-based 256-D + MLP pipeline.)*
- **Confidence Safeguard:** Predictions with top confidence $< 0.45$ set `requires_manual_confirmation = True`.

### 5.2 Model 2: Multi-Factor Severity & Dynamic SLA Engine (`severity_engine.py`)
Calculates a clamped priority score $S \in [1.0, 10.0]$:
$$S = \text{clamp}_{[1,10]}\Big(B_{\text{category}} + W_{\text{location}} + W_{\text{asset}} + \min(0.6 \cdot R, 2.0)\Big)$$
- **Category Base Weights:** `Electrical` (7.5), `Water Leakage` (7.0), `Infrastructure Damage` (6.5), `Plumbing` (5.5), `Furniture` (4.0), `Cleanliness` (3.0).
- **Regex Safety Escalation:** Description scanning for critical triggers (`spark`, `shock`, `fire`, `smoke`, `short circuit`, `exposed wire`, `gas`, `collapse`) forces $S \ge 9.2$; high hazards (`flood`, `leak`, `broken glass`, `ceiling fall`) force $S \ge 7.5$.
- **Dynamic SLA Assignment:** `Critical` ($\ge 8.5$ or critical trigger) → **4h**; `High` ($\ge 6.5$) → **12h**; `Medium` ($\ge 4.5$) → **24h**; `Low` ($< 4.5$) → **48h**.

### 5.3 Model 3: Cosine Similarity Duplicate Detector (`duplicate_detector.py`)
Computes cosine similarity $\frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\| \|\mathbf{v}\|}$ against `AIPrediction.feature_vector` of open tickets and adds spatial bonuses (`+0.15` same room, `+0.05` same building, `+0.20` same asset, `+0.08` same category). When integrated in `report_issue_view` with `threshold=0.70`, matching tickets set `is_duplicate = True` and link `parent_ticket`.

### 5.4 Model 4: CV Resolution Verification Assistant (`verification_assistant.py`)
Compares `BEFORE` and `AFTER` repair images:
- **Fake/Identical Re-upload Check:** If embedding cosine similarity $\ge 0.985$, returns `SUSPICIOUS_IDENTICAL_PHOTO` (`is_valid_evidence = False`) and triggers a warning in the technician portal.
- **Structural & Edge Change Analysis:** Computes grayscale mean absolute pixel difference (scaled `0–100`) and Laplacian edge energy reduction to assist student/admin sign-off.

### 5.5 Model 5: Predictive Maintenance & MTBF Analytics (`recurring_analytics.py`)
Aggregates database history to flag **Building Hotspots** ($\ge 2$ tickets or $\ge 1$ critical hazard), calculate **Mean Time Between Failures (MTBF)** in days per `InfrastructureAsset`, assign health tiers (`STABLE`, `NEEDS_OVERHAUL` at $\ge 2$ failures, `CRITICAL_REPLACE` at $\ge 3$ failures), compute department SLA breaches, and output preventive recommendations.

### 5.6 RESTful API Endpoints (`backend/api/views.py`)
Six JSON endpoints under `/api/v1/`: `GET /tickets/`, `GET /tickets/<ticket_id>/`, `GET /departments/`, `GET /buildings/`, `GET /stats/`, and `POST /ai/classify/` (multipart image inference).

---

## CHAPTER 6: PROJECT PLANNING AND TESTING

### 6.1 Testing Strategy & Automated Suite (`tests/`)
The project includes seven verification scripts covering authentication/RBAC (`test_phase3_auth.py`), landing UI (`test_phase4_landing.py`), student ticket lifecycle (`test_phase5_6_student_tickets.py`), AI classifier & SLA (`test_phase7_8_ai_engine.py`), technician/admin workflows (`test_phase9_10_maintenance_admin.py`), advanced AI duplicate/verification/MTBF (`test_phase11_12_13_advanced_ai.py`), and a 15-stage end-to-end integration script (`test_full_system_integration.py`).

**Table 6.1: Key Functional & Edge Test Cases**

| Test ID | Scenario | Input | Expected Outcome |
| :--- | :--- | :--- | :--- |
| **TC-01** | Role Routing & RBAC | Student accesses `/admin-dashboard/` | Blocked and redirected to dashboard |
| **TC-02** | Critical Electrical Triage | Electrical image + `"spark and smoke"` | `Electrical`, `Critical` ($\ge 9.2$), `4h` SLA, `DEPT-ELEC` |
| **TC-03** | Duplicate Flagging | Re-upload same photo in same room | `is_duplicate=True`, linked `parent_ticket` |
| **TC-04** | Identical After-Photo Fraud | Same before image uploaded as after proof | `similarity >= 0.985` → `SUSPICIOUS_IDENTICAL_PHOTO` warning |
| **TC-05** | Closed-Loop Verification | Reporter approves repair with 5-star rating | `status -> Resolved`, `resolved_at` stamped |
| **TC-06** | Null Verifier Safety Check | Open detail page while `Awaiting Verification` | Renders `Pending Human Verification` cleanly (`200 OK`) |

---

## CHAPTER 7: RESULTS, DISCUSSION AND LIMITATIONS

### 7.1 Model 1 Evaluation Results (`ai_engine/evaluation/model_evaluation_report.json`)
Training uses 40 base images per class × 6 classes (`240` images created via `PIL.ImageDraw`), expanded via 2 random augmentations each (`720` samples total) and split 75/25 stratified (`540` train / `180` test, 30 per class):
- **Accuracy:** `100.0%` (`1.0`) | **Weighted Precision:** `1.0` | **Weighted Recall:** `1.0` | **Weighted F1-Score:** `1.0`

### 7.2 Closed-Loop Portal Verification
Direct testing of live ticket `CF-2026-0008` (`Status: Awaiting Verification`, Reporter: `Manish`) confirmed `200 OK` rendering on both `/student/dashboard/` (with visible colored `badge-status-awaiting-verification`) and `/issues/CF-2026-0008/`, alongside `python backend/manage.py check` returning zero issues.

### 7.3 Honest Technical Limitations
1. **Synthetic Dataset & Augmentation Leakage:** Base images in `ai_engine/datasets/` are synthetically drawn using `PIL.ImageDraw`, and augmentation occurs *before* `train_test_split`, causing augmented variants of the same base image to appear in both splits. Consequently, the 100% test metric does not generalize reliably to cluttered real-world smartphone photographs.
2. **Naming Inconsistency in Metadata:** Model version labels say `MobileNetV2`, whereas implementation uses 256-D engineered features + scikit-learn `MLPClassifier`.
3. **Manual Staff Selection & Non-Blocking Fraud Check:** Department assignment is automatic, while individual technician assignment requires Admin action; Model 4 warns on identical before/after photos without hard-blocking submission.
4. **External CDN Dependency:** Bootstrap 5 and Chart.js load via CDN, requiring internet connectivity during live demonstration.

---

## CHAPTER 8: CONCLUSION AND FUTURE SCOPE

### 8.1 Conclusion
**Vyavastha (CampusFix AI)** successfully delivers an end-to-end, role-based, closed-loop smart campus maintenance system uniting Django 5.2, DRF APIs, a 15-model relational schema, and five specialized AI/ML modules. By requiring before-and-after photographic proof, automated safety-hazard escalation, duplicate detection, and reporter approval before closure, the platform eliminates premature ticket closures and equips campus administrators with actionable MTBF intelligence.

### 8.2 Future Scope
1. **Real Campus Dataset & True Transfer Learning:** Collect 300–500 real campus photographs per class, split prior to augmentation, and extract deep embeddings using `torchvision` MobileNetV2.
2. **Multimodal Text + Vision Fusion:** Combine `TfidfVectorizer` + Logistic Regression on ticket descriptions with visual embeddings to handle blurry/dark photos.
3. **QR-Code Asset Tagging:** Attach printed QR stickers to campus equipment to auto-populate `building`, `floor`, `room_or_area`, and `asset_id`.
4. **Hard-Blocking Fake Proofs & Automated SLA Cron:** Enforce hard rejection when Model 4 detects $\ge 0.985$ similarity and trigger scheduled `TYPE_SLA_WARNING` alerts.

---

## REFERENCES

[1] A. Kotian et al., “An Intelligent System for Predictive Maintenance and Automated Troubleshooting in Laboratory Environments,” in *Proc. INSPIRE*, 2025, pp. 659–664, doi: 10.1109/INSPIRE67328.2025.11300558.

[2] R. Yasmin et al., “Combining IoT Deployment and Data Visualization: Experiences Within Campus Maintenance Use-Case,” in *Proc. NOF*, 2018, pp. 101–105, doi: 10.1109/NOF.2018.8598127.

[3] H. Wang et al., “An Intelligent Industrial Visual Monitoring and Maintenance Framework Empowered by Large-Scale Visual and Language Models,” *IEEE Trans. Ind. Cyber-Phys. Syst.*, vol. 2, 2024, pp. 166–175, doi: 10.1109/TICPS.2024.3414292.

[4] X. Yang et al., “Multimodal Large Models for Predictive Maintenance, Workflow Optimization, and Industrial Risk Control,” in *Proc. AIITA*, 2026, doi: 10.1109/AIITA69518.2026.11567057.

[5] D. Nabiyeva et al., “Raspberry Pi–Driven Digital Twin of Optical Sensor Networks for Predictive Maintenance in Smart Campuses,” in *Proc. OPTIMA*, 2025, doi: 10.1109/OPTIMA67660.2025.11380382.

[6] Kishor N. et al., “Smart Hostel Management System: An Integrated Platform for Biometric Attendance, Geo-Fencing, and Automated Facility Operations,” in *Proc. ACROSET*, 2026, doi: 10.1109/ACROSET70960.2026.11742463.

[7] D. K. Karuppasamy et al., “Streamlining Hostel Administration through Real Time Event Triggers and Priority Based Complaint Sorting Algorithm with React Native and AWS Integration,” in *Proc. AIMLA*, 2025, doi: 10.1109/AIMLA63829.2025.11040367.

[8] Dr. Binju Saju et al., “An NLP-Based Chatbot System for Automated Grievance Classification and Management,” in *Proc. ICIMRBE*, 2026, doi: 10.1109/ICIMRBE70745.2026.11709984.

[9] K. S. N. Gowtham et al., “A Machine Learning Integrated Framework for Automated Civic Complaint Validation and Prioritization in Smart City Governance,” in *Proc. ICSSAS*, 2026, doi: 10.1109/ICSSAS68835.2026.11559493.

[10] E. Esmaeeli et al., “Managing Maintenance Backlogs: An Integrated Multi-Criteria Decision-Making and Optimization Approach,” *IEEE Access*, vol. 13, 2025, doi: 10.1109/ACCESS.2025.3572411.
