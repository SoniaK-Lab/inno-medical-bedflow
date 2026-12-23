# BestFlow

## Smart Hospital Intelligence & Management Platform

**Tagline:** Better Decisions. Smarter Hospitals.

BestFlow is the product vision for a modular hospital operations and intelligence platform. It brings hospital workflows, resources, services, analytics, and decision support into one governed environment.

The existing `inno-medical-bedflow` repository is the initial foundation: its current bed/room occupancy ingestion, forecasting benchmarks, sensitivity analysis, horizon-wise error analysis, and origin-level robustness work become the first capability area within BestFlow. This document establishes the product direction; it does not claim that the full platform has already been implemented.

## Product goals

1. **Operational excellence:** improve coordination and use of hospital resources.
2. **Patient experience:** reduce avoidable waiting and friction across care journeys.
3. **Predictive intelligence:** identify demand patterns, operational risks, and uncertainty early.
4. **Responsible automation:** automate repeatable administrative workflows while keeping people in control of consequential decisions.

## Documentation and product design

- [Detailed module specification — Persian](docs/BESTFLOW_MODULE_SPECIFICATION_FA.md): module goals, sub-capabilities, inputs, outputs, KPIs, dependencies, current status and future scope.
- [Module catalogue](docs/BESTFLOW_MODULE_CATALOG.md): domain map, implementation status and definition of done.
- [Architecture](docs/BESTFLOW_ARCHITECTURE.md): layers, module boundaries, shared contracts and cross-module interactions.
- [Development roadmap](docs/BESTFLOW_ROADMAP.md): staged delivery, exit criteria and next implementation priorities.

## Architecture at a glance

BestFlow is organized as a layered, API-first **modular monolith** initially. Modules have explicit boundaries and contracts while sharing platform capabilities for identity, audit, data governance, integration, and observability. Services can be extracted later only when scale, reliability, or independent deployment needs justify it.

- **Experience layer:** executive, department, clinician, workforce, and patient-facing interfaces.
- **Hospital domain modules:** bed/capacity, patient flow, emergency, workforce, operating room, pharmacy, inventory, equipment, appointments, diagnostics, finance, facilities, quality, and safety.
- **Intelligence layer:** forecasting, risk, optimization, simulation, explainability, anomaly detection, and an AI copilot.
- **Data and integration layer:** validated ingestion, canonical data models, event processing, analytics storage, and HIS/EHR interoperability.
- **Platform foundation:** identity and access, privacy, audit, monitoring, backup, and governance.

## Delivery principles

- Build one independently testable module at a time.
- Distinguish observed facts, model predictions, and hypothetical scenario outputs in every UI and API.
- Record data provenance, freshness, quality, and permitted use.
- Require human approval for consequential clinical and operational actions.
- Do not infer hospital capacity, ward structure, or clinical suitability from room-occupancy data alone.
- Validate with each participating hospital before making operational performance claims.
- Do not advertise planned domains as implemented capabilities.

## Current repository capabilities

The repository currently includes prototype or research capabilities for:

- Bed/room occupancy research, forecasting experiments and model comparisons.
- Descriptive patient-flow event aggregation and hourly event-volume forecasting.
- Descriptive emergency visit analytics.
- Aggregate role/shift workforce coverage and hourly demand forecasting.
- Historical RKI/DIVI ICU research metrics.
- Optional MatchRN workforce research endpoints requiring local research artifacts.
- A local dashboard with synthetic demo data and separate research panels.
- An initial PostgreSQL migration and repository adapter.

These capabilities have specific limitations. See [the module catalogue](docs/BESTFLOW_MODULE_CATALOG.md) and [the detailed specification](docs/BESTFLOW_MODULE_SPECIFICATION_FA.md).

## Current maturity and limitations

BestFlow is a product architecture and development roadmap, not a completed hospital information system. The current repository does not yet provide live HIS/EHR integration, verified live bed-capacity management, complete patient-level workflows, production-grade clinical decision support, production authentication/authorization/audit, or multi-hospital operational validation.

The documented bed-forecasting core claims TRL 4 based on laboratory evidence; TRL 5 is not claimed. Adding product modules or offline research experiments alone does not establish a higher TRL. Hospital-specific validation in a relevant environment is required.
