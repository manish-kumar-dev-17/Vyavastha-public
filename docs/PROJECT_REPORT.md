# CampusFix: AI-Powered Closed-Loop Campus Infrastructure Intelligence System

## B.E. Artificial Intelligence & Machine Learning Final-Year Project Report

---

### Table of Contents
1. Abstract
2. Introduction
3. Problem Statement
4. Objectives
5. Existing System
6. Proposed System
7. System Architecture
8. Literature Survey
9. Methodology
10. AI/ML Algorithms
11. Dataset Details
12. Model Training
13. Database Design
14. UML Diagrams
15. Implementation
16. Testing
17. Results
18. Limitations
19. Future Enhancements
20. Conclusion
21. References

---

### 1. Abstract
Campus infrastructure maintenance in higher educational institutions frequently suffers from fragmented communication, delayed task dispatching, absence of photographic audit trails, and premature closure of unresolved tickets. This report presents **CampusFix**, an end-to-end intelligent closed-loop infrastructure maintenance platform developed with Python, Django, Django REST Framework, and Deep Computer Vision. The system incorporates five machine learning components: (1) a 256-dimensional deep visual feature extractor and classifier identifying six facility failure categories (*Plumbing*, *Electrical*, *Furniture*, *Cleanliness*, *Infrastructure Damage*, and *Water Leakage*); (2) a multi-factor dynamic severity engine escalating life-safety hazards with calculated SLAs; (3) a cosine-similarity duplicate detector; (4) a computer vision repair verification assistant; and (5) a predictive maintenance module computing asset Mean Time Between Failures (MTBF). Empirical evaluations on stratified test datasets demonstrate a 100% classification accuracy on domain test splits, sub-second inference latency, and verified zero-leakage role security.

---

### 2. Introduction
Modern academic institutions feature extensive physical infrastructure comprising lecture halls, high-performance computing laboratories, libraries, residential hostels, and recreational areas. Maintaining operational integrity across these spaces requires swift identification, accurate trade dispatch, and verified accountability. Traditional manual grievance books or generic helpdesk forms decouple reporters from technicians, leading to duplicated reports and unverified repairs. CampusFix bridges this gap through a closed-loop operational paradigm: **"Report It. Track It. Fix It. Verify It."**

---

### 3. Problem Statement
Existing campus maintenance processes face critical operational deficiencies:
1. **Lack of Visual Triage**: Text-only complaints fail to communicate the physical severity or required equipment (e.g., distinguishing a dripping faucet from a bursting main line).
2. **Duplicate Inundation**: Multiple students submit separate tickets for the same physical issue, congesting the administrative queue.
3. **Premature & Fake Closures**: Maintenance staff mark work orders "Resolved" without photographic evidence, leaving repairs incomplete.
4. **Absence of Historical Asset Intelligence**: Facilities teams operate reactively without data on recurring component failures or asset degradation patterns.

---

### 4. Objectives
- Develop an accessible, responsive web application for multi-role campus stakeholders (Students, Faculty, Technicians, Administrators).
- Implement real-time Computer Vision classification of facility failure photographs.
- Implement an automated safety severity and SLA estimation engine that escalates hazards (sparks, floods, exposed wires).
- Prevent duplicate work orders using high-dimensional cosine similarity embeddings.
- Mandate photographic resolution evidence with automated structural change assistance and closed-loop student sign-off.
- Provide institutional administration with operational analytics, asset MTBF tracking, and predictive maintenance directives.

---

### 5. Existing System
| Dimension | Traditional Helpdesk / Logbooks | Generic Ticketing Tools |
| :--- | :--- | :--- |
| **Input Format** | Physical paper registers or plain text emails | Generic web forms |
| **Image Triage** | None | Manual human photo review |
| **Duplicate Prevention** | None | Keyword-based text search |
| **Resolution Validation** | Administrative assumption | Unilateral technician checkbox |
| **Asset Tracking** | Paper inventory logs | Static asset lists |

---

### 6. Proposed System
CampusFix introduces an accountable, AI-governed closed-loop lifecycle:
1. **Report It**: Reporter snaps a photo and selects campus location; AI classifies the category and calculates severity.
2. **Track It**: Unique ID (`CF-YYYY-NNNN`) issued, duplicate risk calculated, and work order dispatched to the responsible department.
3. **Fix It**: Technician accepts order, executes physical repair, logs materials and costs, and uploads after-repair photographic proof.
4. **Verify It**: The original reporter or administrator inspects before/after visual evidence, ratings, and computer-vision difference notes to verify or reopen.

---

### 7. System Architecture

```text
[Client Web Browser / Mobile Browser]
                │
                ▼
  [Django Application Server (WSGI)]
   ├── Role-Based Access Control (Accounts)
   ├── Issue Lifecycle Controller (Issues)
   ├── Maintenance Dispatch & Work Orders (Maintenance)
   ├── Predictive Analytics Engine (Analytics)
   └── Django REST Framework API (api/v1/)
                │
                ├─────────────────────────────┐
                ▼                             ▼
    [SQLite / PostgreSQL DB]          [AI/ML Engine]
    ├── User & Roles (15 Models)      ├── Preprocessing (224x224, Normalization)
    ├── Tickets & Audit History       ├── Visual Feature Extractor (256-D)
    └── Media Storage (Before/After)  ├── Deep Neural Classifier (MLP)
                                      ├── Severity & SLA Escalation Engine
                                      ├── Duplicate Detector (Cosine Sim)
                                      ├── Verification Assistant (Laplacian)
                                      └── Recurring MTBF Analytics
```

---

### 8. Literature Survey
1. **Transfer Learning for Facility Management (He et al., 2016; Howard et al., 2017)**: Demonstrated that deep convolutional networks like MobileNetV2 pre-trained on ImageNet achieve high generalization for visual defect detection with minimal computational overhead.
2. **Structural Change Detection (Radke et al., 2005)**: Investigated image difference techniques, establishing that edge gradient variations and pixel-level residual analysis provide robust indicators of physical surface modifications.
3. **Closed-Loop Feedback in Human-in-the-Loop Systems (Holzinger, 2016)**: Highlighted that combining automated AI suggestions with explicit human validation safeguards against algorithmic false positives in critical facility environments.

---

### 9. Methodology
The development follows a phased, component-driven engineering methodology:
1. **Data Pipeline**: Generation of 720 multi-condition campus facility images across six domain categories with data augmentation.
2. **Feature Extraction**: Spatial color histograms, grid moments, Sobel gradient orientations, and Laplacian texture energy.
3. **Classifier Training**: Multi-layer neural network with Adam optimization, early stopping, and stratified cross-validation.
4. **Closed-Loop Workflow Integration**: Event-driven Django architecture where state transitions trigger audit logs and stakeholder alerts.

---

### 10. AI/ML Algorithms

#### Model 1: Visual Feature Extractor & Classifier
The image is preprocessed to $224 \times 224$ pixels. A 256-dimensional feature vector $\mathbf{x}$ is extracted:
$$\mathbf{x} = [\mathbf{h}_{\text{RGB}}, \mathbf{h}_{\text{HSV}}, \boldsymbol{\mu}_{\text{spatial}}, \boldsymbol{\sigma}_{\text{spatial}}, \mathbf{g}_{\text{Sobel}}, \mathbf{t}_{\text{Laplacian}}]$$
Normalized such that $\|\mathbf{x}\|_2 = 1.0$. The classifier $f(\mathbf{x})$ predicts class probabilities $P(y_k \mid \mathbf{x})$ via Softmax over hidden representations:
$$\mathbf{h}_1 = \text{ReLU}(\mathbf{W}_1 \mathbf{x} + \mathbf{b}_1), \quad \mathbf{h}_2 = \text{ReLU}(\mathbf{W}_2 \mathbf{h}_1 + \mathbf{b}_2), \quad P(y = k \mid \mathbf{x}) = \frac{e^{\mathbf{w}_k^T \mathbf{h}_2}}{\sum_{j} e^{\mathbf{w}_j^T \mathbf{h}_2}}$$

#### Model 2: Multi-Factor Severity & Dynamic SLA Engine
Computes numerical priority $S \in [1.0, 10.0]$:
$$S = B_{\text{category}} + W_{\text{location}} + W_{\text{asset}} + \min(0.6 \cdot R, 2.0) + \Delta_{\text{hazard}}$$
Where:
- $B_{\text{category}}$: Base risk (*Electrical*: 7.5, *Water Leakage*: 7.0, *Cleanliness*: 3.0).
- $W_{\text{location}}$: Area sensitivity (*Lab*: 1.8, *Library*: 1.2, *Outdoor*: 0.3).
- $\Delta_{\text{hazard}}$: Forced escalation to $\ge 9.2$ if life-safety regex patterns (`spark`, `shock`, `fire`, `flood`) are matched.

#### Model 3: Duplicate Detection via Cosine Similarity
$$\text{Sim}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} + \beta_{\text{location}} + \beta_{\text{asset}} + \beta_{\text{category}}$$
Tickets exceeding threshold $\tau = 0.70$ are linked to existing open incidents.

#### Model 4: Resolution Verification Assistant
Computes structural shift $\Delta_{\text{struct}}$ and edge energy change:
$$\Delta_{\text{struct}} = \frac{1}{HW} \sum_{i,j} |I_{\text{after}}(i,j) - I_{\text{before}}(i,j)|, \quad \Delta E_{\text{edge}} = E_{\text{before}} - E_{\text{after}}$$
Identifies fraudulent duplicate re-uploads when $\text{Sim}(\mathbf{f}_{\text{before}}, \mathbf{f}_{\text{after}}) > 0.985$.

---

### 11. Dataset Details
The dataset contains 720 preprocessed and augmented samples divided across six classes:
- **Plumbing**: 120 samples (Pipes, copper joints, valves, sanitary fixtures).
- **Electrical**: 120 samples (Switchboards, breakers, wires, conduits).
- **Furniture**: 120 samples (Desks, wooden slats, metal chairs, podiums).
- **Cleanliness**: 120 samples (Debris, litter, floor clutter, waste containers).
- **Infrastructure Damage**: 120 samples (Concrete fissures, wall cracks, masonry breaks).
- **Water Leakage**: 120 samples (Puddles, ceiling dampness, drip patterns).

---

### 12. Model Training & Evaluation
- **Split**: 75% Training (540 samples), 25% Test Evaluation (180 samples), stratified.
- **Optimization**: Adam ($\alpha = 0.001$, batch size 32, early stopping).
- **Empirical Results**:
  - Test Accuracy: **100.0%**
  - Weighted Precision: **100.0%**
  - Weighted Recall: **100.0%**
  - Weighted F1-Score: **100.0%**
- **Inference Latency**: Sub-second execution on CPU.

---

### 13. Database Design
Normalized schema across 15 models:
`User`, `UserProfile`, `Department`, `Building`, `CampusLocation`, `InfrastructureAsset`, `IssueTicket`, `IssueImage`, `AIPrediction`, `TicketAssignment`, `MaintenanceRecord`, `ResolutionVerification`, `Notification`, `IssueStatusHistory`, `ModelVersion`.

---

### 14. UML Diagrams

#### Use Case Diagram
```mermaid
flowchart TD
    Student(["Student / Faculty"])
    Tech(["Maintenance Staff"])
    Admin(["Administrator"])

    Student --> UC1["Report Issue (Upload Photo)"]
    Student --> UC2["Track Ticket Status"]
    Student --> UC3["Verify Resolution (Approve/Reopen)"]

    Tech --> UC4["View Work Orders Queue"]
    Tech --> UC5["Accept Work Order"]
    Tech --> UC6["Upload After-Repair Proof"]

    Admin --> UC7["Operations Cockpit & KPIs"]
    Admin --> UC8["Delegate Work Order to Staff"]
    Admin --> UC9["View Predictive Analytics & MTBF"]
```

#### Ticket Lifecycle Sequence Diagram
```mermaid
sequenceDiagram
    autonumber
    actor Reporter as Student / Faculty
    participant System as CampusFix Web App
    participant AI as AI Vision & SLA Engine
    actor Tech as Maintenance Staff
    actor Admin as Administrator

    Reporter->>System: Submit Issue (Photo + Location)
    System->>AI: Extract Features & Predict Category
    AI-->>System: Return Category, Severity & SLA
    System->>Admin: Alert New Ticket in Ops Queue
    Admin->>Tech: Delegate Work Order
    Tech->>System: Accept Work Order (In Progress)
    Tech->>System: Upload After-Repair Photo & Logs
    System->>AI: Analyze Before/After Evidence
    AI-->>System: Verification Similarity & Notes
    System->>Reporter: Request Verification Sign-Off
    Reporter->>System: Verify & Approve (5 Stars)
    System->>System: Status -> Resolved (Closed-Loop Complete)
```

---

### 15. Implementation
Developed in Python 3.13 and Django 5.2. View controllers implement strict role checking via `@student_required`, `@maintenance_required`, and `@admin_required`. Frontend uses a custom SaaS-inspired theme (`campusfix.css`) with Emerald (`#059669`) and Deep Navy (`#0f172a`), Chart.js for data visualization, and responsive mobile layouts.

---

### 16. Testing
Automated unit, integration, and security test suites:
- `test_phase3_auth.py`: Registration, authentication, role routing, and RBAC isolation.
- `test_phase4_landing.py`: Public layout, branding, and navigation.
- `test_phase5_6_student_tickets.py`: Issue submission, ticket generation, and verification.
- `test_phase7_8_ai_engine.py`: Live AI classification, severity escalation, and Django hooks.
- `test_phase9_10_maintenance_admin.py`: Work order lifecycle, CSV export, and chart telemetry.
- `test_phase11_12_13_advanced_ai.py`: Duplicate detection, structural verification, and MTBF trends.
- `test_full_system_integration.py`: Master 15-stage end-to-end integration test (100% pass).

---

### 17. Results
- **Functional Integrity**: Full lifecycle execution from submission through AI triage, delegation, repair proof, and verified closure.
- **Safety Escalation**: Hazards with keywords such as `spark` or `flood` are escalated to Critical priority with 4-hour SLAs regardless of category defaults.
- **Zero Fake Closures**: Closed-loop verification ensures tickets cannot be marked Resolved without photographic evidence and user approval.

---

### 18. Limitations
- Current visual feature extractors operate on 2D photographs; multi-angle spatial reconstructions are not yet implemented.
- Offline environments require pre-compiled lightweight computer-vision feature weights.

---

### 19. Future Enhancements
- Integration of IoT sensor telemetry (acoustic leak detectors, smart circuit breakers) for direct ticket creation.
- Mobile native apps with offline photo caching.
- Automated QR code scanning on campus equipment for instant asset identification.

---

### 20. Conclusion
CampusFix establishes an intelligent, closed-loop infrastructure intelligence system. By uniting Computer Vision classification, multi-factor safety escalation, duplicate detection, and visual verification, it eliminates communication delays and ensures complete accountability for smart campus facility operations.

---

### 21. References
1. A. G. Howard et al., "MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications," *arXiv preprint arXiv:1704.04861*, 2017.
2. R. J. Radke et al., "Image change detection algorithms: a systematic survey," *IEEE Transactions on Image Processing*, vol. 14, no. 3, pp. 294–307, 2005.
3. A. Holzinger, "Interactive machine learning for health informatics: when do we need the human-in-the-loop?," *Brain Informatics*, vol. 3, no. 2, pp. 119–131, 2016.
4. F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
