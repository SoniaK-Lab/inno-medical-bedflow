# BestFlow Module Catalogue

This catalogue separates the **product target** from the **capabilities present in the repository**. A module listed as planned is not implemented merely because its domain appears in the architecture.

**Detailed Persian module specification:** [BESTFLOW_MODULE_SPECIFICATION_FA.md](BESTFLOW_MODULE_SPECIFICATION_FA.md)

## 1. Implementation status

| Domain / module | Current repository evidence | Status and boundary |
|---|---|---|
| Bed / room occupancy and forecasting | Research package, Utah room-occupancy pipeline, NY occupancy model experiments and model comparisons | Research prototype. Utah room data does not establish staffed-bed capacity, ward occupancy or live census. |
| Patient flow | `POST /api/v1/patient-flow/summary`, `POST /api/v1/patient-flow/forecast` | Prototype analytics over supplied pseudonymous event batches and hourly aggregates; not live ADT integration. |
| Emergency analytics | `POST /api/v1/emergency/summary` | Descriptive arrival, assessment-wait and completed length-of-stay summaries; no triage or clinical prioritization. |
| Workforce coverage | `POST /api/v1/workforce/coverage`, `POST /api/v1/workforce/forecast` | Aggregate role/shift coverage and demand forecasts; not a roster optimizer or safe-staffing validator. |
| ICU capacity intelligence | `GET /api/v1/icu-capacity/research-metrics` | Read-only historical Germany-wide RKI/DIVI research snapshot through 2023-04-04; not live hospital capacity. |
| MatchRN workforce research | Research metrics and research prediction endpoints, dependent on local artifacts | Optional research path; historical survey data are not live staff rosters or a staffing recommendation. |
| Dashboard | Local development dashboard and synthetic demo panels | Prototype UI; no authentication, authorization, audit store or live HIS/EHR connection. |
| PostgreSQL persistence | Initial migration and repository adapter | Foundation only; no provisioned database and API persistence is not wired automatically. |
| Operating room, pharmacy, inventory, equipment, appointments, laboratory, imaging, finance, facilities, quality/safety, clinical support | Product catalogue and roadmap | Planned capabilities; no complete operational modules in this version. |

## 2. Domain catalogue

| Domain | Module | Initial responsibilities | Key data dependencies |
|---|---|---|---|
| Capacity | Bed and capacity | Bed/room inventory, status, availability, capacity provenance and occupancy analysis | Authoritative bed/ward inventory and status events |
| Patient flow | Patient flow | Admission, transfer, discharge, throughput and event-time analysis | Authorized ADT / patient movement events |
| Patient flow | Emergency | Arrival volume, assessment wait, open visits and throughput analytics | ED arrival and workflow timestamps |
| Patient flow | Admission and discharge workflow | Administrative workflow coordination and task tracking | HIS/EHR workflow events and local policy |
| Patient flow | Patient transport | Internal transfer requests and coordination | Transport requests, locations and resources |
| Workforce | Staff management | Workforce registry and role/skill availability | HR and workforce systems |
| Workforce | Shift planning | Constraint-aware scheduling and coverage analysis | Contracts, skills, availability and labor rules |
| Perioperative | Operating room | Schedule, utilization, turnover and recovery coordination | Theatre schedule and procedure events |
| Medication | Pharmacy | Inventory workflow, expiry and replenishment signals | Pharmacy inventory and dispensing systems |
| Supply chain | Inventory and procurement | Stock, expiry, reorder and supplier analytics | ERP, inventory and purchasing records |
| Assets | Equipment management | Asset availability, maintenance and downtime | Asset registry and maintenance records |
| Access | Appointments and clinics | Scheduling, cancellations, attendance and wait times | Scheduling and outpatient systems |
| Diagnostics | Laboratory workflow | Order-to-result process analytics | LIS integration and timestamps |
| Diagnostics | Imaging workflow | Scheduling and process analytics | RIS/PACS integration metadata |
| Finance | Billing and revenue | Billing workflow and financial analytics | Finance and billing systems |
| Facilities | Energy and facilities | Energy, maintenance and building operations | Building-management and meter systems |
| Governance | Quality and safety | Incidents, audits and quality indicators | Authorized quality and safety records |
| Clinical support | Clinical decision support | Governed workflow support and evidence display | Validated clinical data, protocols and approvals |

## 3. Shared intelligence capabilities

| Capability | Reuse across | Required safeguards |
|---|---|---|
| Forecasting | ED demand, appointments, inventory, staffing and occupancy | Temporal validation, uncertainty communication and drift monitoring |
| Risk engine | Capacity, stockout, delay and equipment downtime | Local calibration, transparent thresholds and false-alert review |
| Optimization | Staff schedules, theatre schedules and resource allocation | Explicit constraints, fairness, feasibility and human approval |
| What-if simulation | Capacity, staffing, demand and resource scenarios | Clearly label assumptions and simulated outputs |
| Explainability | Forecasts, risks and recommendations | Faithful explanations, provenance and limitations |
| Anomaly detection | Data quality and operational monitoring | Alert triage and feedback to reduce noise |
| AI copilot | Authorized cross-module analytics | Source citations, permission checks and read-only first release |

## 4. Recommended implementation sequence

1. Platform foundation, module contracts, API conventions and data-quality controls.
2. Bed/room occupancy research foundation and patient-flow analytics.
3. Emergency-flow analytics and operational dashboard.
4. Workforce coverage and demand analytics.
5. Hospital-specific data integration and capacity validation.
6. Operating-room and equipment workflows.
7. Pharmacy, inventory and procurement.
8. Appointments, outpatient services and diagnostics.
9. Finance, facilities, quality and safety.
10. Governed AI copilot and deeper clinical workflow support only after clinical governance and validation.

## 5. Definition of done for a module

- Scope, users, workflows, exclusions and product owner documented.
- Data source, permission, provenance, freshness and quality defined.
- Typed input/output schemas and API contract versioned.
- Authorization and audit requirements implemented before handling sensitive production data.
- Unit, integration and data-quality tests cover valid, invalid, missing, duplicate and late data.
- Synthetic/de-identified fixtures and reproducible examples provided.
- Operational and model metrics defined with an agreed baseline.
- UI and APIs distinguish observed, predicted and scenario results.
- Failure modes, limitations, monitoring and rollback are documented.
- No production or clinical claims without evidence from the intended environment.

## 6. Cross-cutting safeguards

- Do not interpret event counts as current census or staffed capacity.
- Do not interpret aggregate workforce coverage as proof of safe staffing.
- Do not treat a historical national ICU dataset as a live hospital feed.
- Keep clinical decisions and high-impact operational actions under authorized human control.
- Preserve the difference between observed data, predictions and hypothetical scenarios.
- Do not claim TRL advancement solely from adding modules, public data or offline backtests.

For detailed capabilities, inputs, outputs, KPIs, dependencies and status for every module, see [the detailed specification](BESTFLOW_MODULE_SPECIFICATION_FA.md).
