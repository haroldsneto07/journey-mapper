# Cross-Plugin Handoff Patterns

## Document metadata

| Field | Value |
|---|---|
| **File** | `dr-sprint-cross-plugin-handoffs.md` |
| **Primary consumer** | `engineering-lead` agent |
| **Secondary consumers** | `data-architect`, `growth-strategist` |
| **Domain** | Hermeneutical Agents plugin architecture |
| **Version** | 1.0 |
| **Last updated** | 2026-04-13 |

---

## 1. Cross-plugin architecture

### 1.1 The craft plugin ecosystem

The suite operates five autonomous plugin domains, each governed by its own orchestrator agent. These plugins map to the core disciplines required to take a municipal SaaS capability from concept through validated growth.

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   DESIGN    │    │   PRODUCT   │    │ ENGINEERING  │    │    DATA     │    │   GROWTH    │
│   PLUGIN    │───▶│   PLUGIN    │───▶│   PLUGIN     │───▶│   PLUGIN    │───▶│   PLUGIN    │
│             │    │             │    │              │    │             │    │             │
│ Orchestrator│    │ Orchestrator│    │ Orchestrator │    │ Orchestrator│    │ Orchestrator│
│ design-     │    │ product-    │    │ engineering- │    │ data-       │    │ growth-     │
│ director    │    │ strategist  │    │ lead         │    │ architect   │    │ strategist  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                                                                            │
       └────────────────────────────────────────────────────────────────────────────┘
                                    feedback loop
```

Each plugin encapsulates a sprint type—a bounded unit of work with defined inputs, outputs, and quality criteria. The sprint chain represents the canonical flow of work through the system: **Design Sprint → Product Sprint → Dev Sprint → Data Sprint → Growth Sprint**. However, this is not the only valid path. Sprint chains can be partial, parallel, or cyclical depending on the user's starting point and goals.

### 1.2 Core handoff principles

Three non-negotiable principles govern every cross-plugin handoff in the suite:

**Handoffs are always explicit.** No agent autonomously pushes artifacts to another plugin. The sending agent proposes the handoff; the user confirms or rejects it. This mirrors the human-in-the-loop pattern used by LangGraph's `interrupt()` mechanism and OpenAI's Agents SDK `needsApproval` tooling, where the system pauses execution at a boundary, serializes state, and waits for external confirmation before resuming.

**Handoffs are artifact-mediated.** Every handoff carries a defined set of artifacts—structured documents, schemas, diagrams, or data products—that constitute the contract between the sending and receiving plugins. No handoff occurs via unstructured prose alone. This follows the contract-first development principle: the interface specification is the primary deliverable, agreed upon before downstream work begins.

**Handoffs are version-pinned.** At the moment of handoff, every artifact is locked to a specific version. Subsequent changes to the source artifact do not automatically propagate—they require a new explicit handoff. This prevents the downstream equivalent of schema drift, where upstream changes silently corrupt downstream work.

### 1.3 Architectural pattern: orchestrated handoff with human gate

our handoff pattern most closely resembles the **orchestration-based saga pattern** used in distributed systems, combined with a mandatory human confirmation gate. Unlike choreography-based approaches where services react to events autonomously, our orchestrators explicitly propose and manage handoffs with the user acting as the central decision-maker.

This design choice reflects two realities: municipal government work carries regulatory and compliance weight that prohibits fully autonomous agent action, and the Hermeneutical Agents philosophy treats the user as an interpretive partner rather than a passive consumer.

```
HANDOFF LIFECYCLE:

  Sending Agent          User              Receiving Agent
       │                  │                      │
       │  Propose handoff │                      │
       │─────────────────▶│                      │
       │                  │                      │
       │  Confirm/reject  │                      │
       │◀─────────────────│                      │
       │                  │                      │
       │  Package artifacts (on confirm)         │
       │─────────────────────────────────────────▶│
       │                  │                      │
       │                  │  Acknowledge receipt │
       │                  │◀─────────────────────│
       │                  │                      │
       │                  │  Begin sprint        │
       │                  │─────────────────────▶│
```

---

## 2. Handoff artifact types

Each handoff direction carries a specific artifact payload. Artifacts are categorized as **required** (handoff cannot proceed without them) or **recommended** (enrich the receiving agent's context but are not blocking).

### 2.1 Design → Product

This handoff translates user research and design exploration into structured product requirements.

| Artifact | Type | Format | Description |
|---|---|---|---|
| Personas | Required | JSON/Markdown | Municipal user archetypes (e.g., "City Clerk — 15 years tenure, low tech fluency, processes 200 permits/month") |
| Journey maps | Required | Markdown + ASCII diagram | End-to-end workflows showing current-state pain points and proposed improvements |
| HMW statements | Required | Markdown list | "How Might We" opportunity statements derived from research synthesis |
| Journey insights | Recommended | Markdown | Annotated observations from user interviews, contextual inquiry, or usability testing |
| Design principles | Recommended | Markdown | Constraints and heuristics established during the Design Sprint |

**Government context example.** A Design Sprint exploring municipal permit processing might produce a persona for "Maria, the Building Inspector" with journey maps covering field inspection → office data entry → supervisor review → citizen notification. The HMW statements might include: "How might we eliminate the 48-hour lag between field inspection completion and system record update?"

### 2.2 Design → Engineering

This handoff translates design intent into buildable specifications.

| Artifact | Type | Format | Description |
|---|---|---|---|
| C1 system context diagram | Required | Structurizr DSL / Markdown | Shows the system in context of users and external municipal systems (GIS, ERP, state reporting portals) |
| C2 container diagram | Required | Structurizr DSL / Markdown | Deployable units—web app, API gateway, database, message broker, external integrations |
| UI prototypes | Required | Component specs (Markdown) | Screen-by-screen specifications including states, interactions, responsive behavior, accessibility requirements (WCAG 2.1 AA minimum for government) |
| Design tokens | Recommended | JSON (Style Dictionary format) | Color, typography, spacing, and component-level design decisions |
| Journey maps | Recommended | Markdown | Carried forward from Design → Product for engineering context |

**Structurizr DSL snippet for municipal permit system (C2 level):**

```
workspace {
  model {
    citizen = person "Citizen" "Applies for permits online"
    clerk = person "City Clerk" "Reviews and processes applications"

    permitSystem = softwareSystem "Permit Management System" {
      webApp = container "Web Application" "React SPA" "TypeScript"
      apiGateway = container "API Gateway" "Routes and authenticates" "Kong"
      permitService = container "Permit Service" "Core business logic" "Python/FastAPI"
      documentStore = container "Document Store" "Permit documents, plans" "S3 + PostgreSQL"
      notificationService = container "Notification Service" "Email, SMS alerts" "Python"
    }

    stateReporting = softwareSystem "State Compliance Portal" "External" "Receives quarterly reports"
    gis = softwareSystem "Municipal GIS" "External" "Parcel and zoning data"
  }
}
```

### 2.3 Product → Engineering

This handoff translates product strategy into engineering-actionable specifications.

| Artifact | Type | Format | Description |
|---|---|---|---|
| PRD | Required | Markdown (structured template) | Problem statement, user stories, acceptance criteria, success metrics, scope boundaries |
| Feature specifications | Required | Markdown | Detailed functional requirements per feature, including edge cases and error states |
| C2 container decisions | Required | ADR format (Markdown) | Architecture Decision Records for container-level choices (e.g., "ADR-007: Use event sourcing for permit state transitions") |
| OKRs | Required | Markdown table | Objectives and Key Results that the engineering work must satisfy |
| Priority matrix | Recommended | Markdown table | MoSCoW or weighted scoring of features within the sprint scope |

**Relationship between PRDs and ADRs.** If a sentence in a Product artifact starts with "We will use…" or "The system shall be deployed as…", that decision belongs in an ADR, not the PRD. The PRD defines **what** and **why**; ADRs capture **how** and the reasoning behind technical choices. Every PRD should reference relevant ADRs, and every ADR should trace back to one or more PRD requirements.

### 2.4 Engineering → Data

This handoff defines the data contract—the formal agreement between the engineering plugin (as data producer) and the data plugin (as data consumer).

| Artifact | Type | Format | Description |
|---|---|---|---|
| Data contracts | Required | YAML (ODCS format) | Schema definitions, field semantics, quality expectations, SLAs, ownership |
| Event schemas | Required | AsyncAPI YAML | Event topics, message structures, payload schemas, protocol bindings |
| API specifications | Required | OpenAPI YAML | REST endpoint definitions for any APIs the data plugin will consume |
| Migration notes | Recommended | Markdown | Known schema evolution plans, deprecated fields, upcoming breaking changes |

**Data contract example (ODCS format) for a permit events stream:**

```yaml
dataContractSpecification: 3.1.0
id: "urn:app:contracts:permit-events"
info:
  title: "Permit Lifecycle Events"
  version: "1.2.0"
  owner: "engineering-lead"
  description: "Events emitted by the Permit Service for downstream analytics"
schema:
  - name: permit_submitted
    fields:
      - name: permit_id
        type: string
        format: uuid
        required: true
        description: "Unique permit identifier"
      - name: permit_type
        type: string
        enum: [building, electrical, plumbing, demolition, special_use]
        required: true
      - name: submitted_at
        type: timestamp
        format: "ISO 8601"
        required: true
      - name: applicant_id
        type: string
        required: true
      - name: parcel_id
        type: string
        description: "GIS parcel identifier for zoning validation"
        required: false
quality:
  - type: freshness
    threshold: "15 minutes"
    description: "Events must appear in stream within 15 min of occurrence"
  - type: completeness
    threshold: "99.5%"
    description: "Required fields populated in 99.5% of events"
sla:
  availability: "99.9%"
  retention: "7 years (regulatory requirement for municipal records)"
```

### 2.5 Data → Growth

This handoff provides the growth plugin with validated, queryable data products.

| Artifact | Type | Format | Description |
|---|---|---|---|
| Metrics definitions | Required | Markdown + SQL | Precise definitions of each metric including calculation logic, dimensions, and known caveats |
| Cohort specifications | Required | SQL / JSON | Cohort definitions for segmentation (e.g., "municipalities with population > 50K using permit module for > 6 months") |
| Feature store outputs | Recommended | Parquet / API endpoint | Pre-computed feature vectors for ML-driven growth analysis |
| Data quality report | Recommended | Markdown | Current data quality scores, known gaps, freshness metrics |

### 2.6 Growth → Design

This handoff closes the feedback loop, routing validated experiment results back into the design process to inform the next iteration.

| Artifact | Type | Format | Description |
|---|---|---|---|
| Experiment results | Required | Markdown (structured) | Hypothesis, methodology, sample size, statistical significance, outcome, and recommendation |
| Conversion data | Required | CSV / Markdown table | Funnel metrics with segmentation by municipality size, module, and user role |
| UX friction reports | Required | Markdown | Identified points of user friction with quantitative evidence (drop-off rates, time-on-task, error rates) |
| Feature adoption data | Recommended | Markdown table | Adoption curves and usage patterns per feature and user segment |

**Government context example.** A Growth Sprint analyzing the permit module might surface that municipalities under 10,000 population show a **73% drop-off rate at the document upload step**, with median time-on-task of 4.2 minutes versus 1.1 minutes for larger municipalities. The UX friction report would flag this as a bandwidth/connectivity issue common in rural municipal offices, triggering a new Design Sprint focused on offline-capable document workflows.

---

## 3. Handoff protocol

### 3.1 Handoff message format

When a sending agent determines that its sprint has produced artifacts ready for another plugin, it constructs a handoff proposal message using the following structure:

```markdown
## Handoff Proposal: [Source Plugin] → [Target Plugin]

**Sprint context:** [Brief description of the completed sprint and its goals]

**Artifacts ready for handoff:**
1. [Artifact name] — [format] — [version] — [status: complete/partial]
2. [Artifact name] — [format] — [version] — [status: complete/partial]
3. ...

**Summary of key decisions:**
[2-3 sentences describing the most important decisions or findings
that the receiving agent needs to understand]

**Known gaps or risks:**
[Any incomplete areas, known issues, or dependencies the receiving
agent should be aware of]

**Recommended next steps for [target plugin]:**
[What the sending agent believes the receiving agent should prioritize]

---
Should I hand off these artifacts to [target-agent-name]?
```

The final line—the explicit user confirmation prompt—is mandatory. No handoff proceeds without it.

### 3.2 User confirmation flow

The user has four response options to a handoff proposal:

| Response | Effect |
|---|---|
| **Confirm all** | All listed artifacts are packaged and sent to the receiving agent |
| **Confirm partial** | User specifies which artifacts to include; others are held back |
| **Reject with feedback** | Handoff does not proceed; user provides guidance on what needs to change |
| **Defer** | Artifacts are bookmarked for future handoff; current sprint continues or concludes |

**Partial handoff handling.** When a user confirms only a subset of artifacts, the sending agent packages only those artifacts but includes metadata noting that additional artifacts exist and were intentionally excluded. This prevents the receiving agent from treating the partial set as complete. The handoff message to the receiving agent includes:

```markdown
**Partial handoff notice:** This handoff includes 3 of 5 available
artifacts. Excluded artifacts: [list]. The user chose to exclude
these intentionally. Do not request or assume access to excluded
artifacts.
```

### 3.3 Artifact packaging

At handoff time, each artifact is wrapped in a metadata envelope:

```yaml
handoff_package:
  id: "handoff-2026-04-13-eng-to-data-001"
  source_plugin: "engineering"
  source_agent: "engineering-lead"
  target_plugin: "data"
  target_agent: "data-architect"
  timestamp: "2026-04-13T14:32:00Z"
  sprint_id: "dev-sprint-permit-v2-batch-processing"
  artifacts:
    - name: "Permit Events Data Contract"
      type: "data-contract"
      format: "odcs-yaml"
      version: "1.2.0"
      version_pinned: true
      checksum: "sha256:a1b2c3d4..."
      status: "complete"
      dependencies:
        - artifact: "Permit Service API Spec"
          version: "3.1.0"
          relationship: "implements"
    - name: "Permit Service API Specification"
      type: "api-spec"
      format: "openapi-yaml"
      version: "3.1.0"
      version_pinned: true
      checksum: "sha256:e5f6g7h8..."
      status: "complete"
  notes: |
    Key change in v1.2.0: added parcel_id field to permit_submitted
    event for GIS integration. Field is optional to maintain backward
    compatibility with existing consumers.
  partial: false
  excluded_artifacts: []
```

**Version pinning is enforced at packaging time.** The `version_pinned: true` flag means the receiving agent works against this exact version. If the source artifact changes after handoff, the change does not propagate—it requires a new handoff. This mirrors the **FORWARD compatibility mode** in schema registries, where producers can evolve independently but consumers remain on pinned versions until they explicitly upgrade.

### 3.4 Receiving agent acknowledgment

When the target agent receives a handoff package, it performs three steps before beginning its sprint:

**Step 1: Artifact validation.** The receiving agent verifies that all required artifacts for its sprint type are present and parseable. If a required artifact is missing or malformed, the agent reports the issue to the user rather than proceeding with incomplete inputs.

**Step 2: Context reconstruction.** The receiving agent reads the handoff metadata, artifact contents, and notes to build its working context. This is analogous to Google ADK's "narrative casting" approach—the receiving agent understands that these artifacts were produced by another agent and interprets them as inputs, not as its own prior work.

**Step 3: Sprint initialization message.** The receiving agent presents an acknowledgment to the user:

```markdown
## Sprint Initialized: [Sprint Type]

**Received from:** [source-agent] via handoff [handoff-id]

**Artifacts received and validated:**
✅ [Artifact 1] — v[X.Y.Z] — valid
✅ [Artifact 2] — v[X.Y.Z] — valid
⚠️ [Artifact 3] — v[X.Y.Z] — valid but [note about gap]

**My understanding of the work ahead:**
[2-3 sentences summarizing what the receiving agent will do
based on the received artifacts]

**Questions or clarifications needed:**
[Any ambiguities the receiving agent identified in the artifacts]

Ready to begin?
```

The user confirms again before the sprint begins. This double-confirmation pattern—once at handoff proposal, once at sprint initialization—ensures the user maintains control at both the sending and receiving boundaries.

---

## 4. Handoff quality gates

### 4.1 Gate architecture

Before a handoff proposal can be presented to the user, the sending agent runs a series of automated quality checks. These gates draw from CI/CD pipeline quality gate patterns, adapted for artifact-level validation rather than code-level validation.

```
QUALITY GATE PIPELINE:

  Artifacts ──▶ [Completeness] ──▶ [Format] ──▶ [Cross-ref] ──▶ [Dependency] ──▶ Propose Handoff
                    Gate             Gate          Gate             Gate
                    
  Any gate failure ──▶ Report to user ──▶ User decides: fix or override
```

### 4.2 Gate 1: Artifact completeness

Each handoff direction has a required artifact manifest. The completeness gate verifies that every required artifact exists and is non-empty.

**Completeness check matrix:**

| Handoff Direction | Required Artifacts | Minimum Completeness Criteria |
|---|---|---|
| Design → Product | Personas, Journey Maps, HMW Statements | Each persona has ≥3 attributes; each journey has ≥3 stages; ≥3 HMW statements |
| Design → Engineering | C1 diagram, C2 diagram, UI prototypes | C1 includes all external system touchpoints; C2 includes all containers; prototypes cover all primary user flows |
| Product → Engineering | PRD, Feature Specs, C2 Decisions, OKRs | PRD has problem statement + ≥1 user story with acceptance criteria; ≥1 ADR; ≥1 OKR with measurable key results |
| Engineering → Data | Data Contracts, Event Schemas, API Specs | All entities in the C2 diagram that emit events have corresponding contracts; schemas parse without errors |
| Data → Growth | Metrics Definitions, Cohort Specs | Each metric has SQL calculation logic; each cohort has inclusion/exclusion criteria |
| Growth → Design | Experiment Results, Conversion Data, Friction Reports | Each experiment has hypothesis + result + statistical significance; friction reports have quantitative evidence |

### 4.3 Gate 2: Format validation

Every artifact must conform to its declared format. This gate runs schema validation against the artifact content.

- **ODCS data contracts**: Validated against the ODCS v3.1.0 JSON Schema
- **OpenAPI specs**: Validated using Spectral linting rules (structural correctness + organizational style)
- **AsyncAPI specs**: Validated against AsyncAPI v3.x schema
- **C4 diagrams in Structurizr DSL**: Parsed for syntactic correctness
- **Markdown artifacts**: Validated for required section headers per template

Format validation catches the "lost-in-translation" anti-pattern early—before the receiving agent encounters a malformed artifact and either fails silently or misinterprets the content.

### 4.4 Gate 3: Cross-reference validation

Artifacts within a handoff package must be internally consistent. The cross-reference gate checks relationships between artifacts.

**Cross-reference rules by handoff direction:**

**Product → Engineering:**
- Every user story in the PRD must map to at least one feature specification
- Every container referenced in C2 decisions (ADRs) must appear in the C2 diagram
- OKR key results must reference metrics that are measurable given the feature specifications

**Engineering → Data:**
- Every service in the C2 diagram that produces data must have a corresponding data contract
- Event names in AsyncAPI specs must match event names in data contracts
- API endpoint paths in OpenAPI specs must be consistent with the data contract's source declarations
- Field types in data contracts must be compatible with the corresponding API response schemas

**Data → Growth:**
- Every metric definition must reference fields that exist in at least one data contract from the most recent Engineering → Data handoff
- Cohort definitions must use dimensions that are present in the available data products

### 4.5 Gate 4: Dependency tracking

The dependency gate verifies that the artifacts being handed off are consistent with the artifacts they depend on from prior handoffs.

**Dependency chain example:**

```
Design Sprint produces C2 diagram v1.0
    │
    ▼
Product Sprint references C2 v1.0 in PRD and ADRs
    │
    ▼
Dev Sprint implements against PRD v1.0 + C2 v1.0
    │
    ▼
Engineering → Data handoff: data contracts must be compatible with C2 v1.0
```

If the Design plugin subsequently updates the C2 diagram to v1.1 (adding a new container), the dependency gate flags that the current engineering artifacts were built against v1.0. The user is informed and can choose to proceed with the v1.0-based handoff or trigger a re-alignment.

**Version pinning at handoff.** Every artifact in a handoff package records the versions of its upstream dependencies. This creates an immutable snapshot of the dependency graph at handoff time—similar to a lockfile in package management. Post-handoff changes upstream do not invalidate the handoff, but they do create a **version divergence** that the system tracks and surfaces when relevant.

---

## 5. Sprint chaining patterns

### 5.1 Sequential chaining (canonical path)

The default sprint chain flows linearly through all five plugins. Each sprint completes, hands off to the next, and the receiving sprint begins.

```
Design Sprint ──▶ Product Sprint ──▶ Dev Sprint ──▶ Data Sprint ──▶ Growth Sprint
    [4-6 hrs]       [3-5 hrs]        [6-10 hrs]     [4-6 hrs]       [4-6 hrs]
```

**When to use:** Greenfield features where the problem space is unexplored, no existing specifications exist, and the team wants to validate assumptions through the full pipeline. Typical for new municipal modules (e.g., building a public records request system from scratch).

**Key property:** Each sprint's output fully satisfies the next sprint's input requirements. The quality gates described in Section 4 enforce this property.

### 5.2 Parallel initiation

A single upstream sprint produces artifacts that enable two or more downstream sprints to run concurrently.

```
                    ┌──▶ Dev Sprint (API + backend)
Product Sprint ─────┤
                    └──▶ Data Sprint (analytics pipeline setup)
```

**When to use:** The Product Sprint produces both engineering specifications (PRD, feature specs, ADRs) and data requirements (metrics definitions, reporting requirements) that are independent of each other. The Dev Sprint and Data Sprint can proceed in parallel because neither depends on the other's output.

**Constraint:** Parallel sprints must eventually synchronize. The Dev Sprint will later hand off data contracts to the Data Sprint, which means the Data Sprint may need to pause or re-align when engineering artifacts become available. The user manages this synchronization point.

**Government context example.** A Product Sprint defining a new compliance dashboard might spawn a parallel Dev Sprint (building the dashboard API and UI) and Data Sprint (defining the metrics pipeline from existing permit data). The Data Sprint can build the pipeline against existing schemas while engineering builds the new endpoints. They converge when the Dev Sprint hands off updated data contracts.

### 5.3 Feedback loops

Growth Sprint findings trigger new upstream sprints, creating iterative improvement cycles.

```
Growth Sprint ──▶ Design Sprint ──▶ Product Sprint ──▶ Dev Sprint
    │                                                       │
    └───────────────────────────────────────────────────────┘
                        (next cycle)
```

**Feedback loop triggers:**
- **Experiment failure**: A/B test shows no improvement → revisit design assumptions
- **UX friction discovery**: Quantitative evidence of user struggle → redesign the interaction
- **Adoption plateau**: Feature usage flattens below target → investigate and iterate
- **Compliance gap**: New state regulation requires workflow changes → full cycle from design

**Convergence requirement.** Every feedback loop must include a **convergence criterion**—a measurable condition under which the loop terminates. Without this, the system enters circular handoffs (see Anti-Patterns, Section 6.5). Examples of convergence criteria: "Loop terminates when permit processing time drops below 24 hours" or "Loop terminates after 3 iterations regardless of outcome."

**Implementation.** Feedback loops are modeled as new sprint chains, not as cycles within a single chain. The Growth Sprint completes, hands off experiment results to Design, and a **new** Design Sprint begins with those results as input. This maintains the acyclic property of each individual sprint chain while allowing iterative improvement across chains—similar to how Temporal handles long-running loops with `Continue-As-New`, atomically creating a fresh execution while preserving context.

### 5.4 Partial sprint chains

Users can enter the sprint chain at any point if they already have the required input artifacts.

```
"I already have a PRD and specs"
    │
    ▼
Dev Sprint ──▶ Data Sprint ──▶ Growth Sprint
```

**Entry requirements by sprint type:**

| Sprint Type | Minimum Required Inputs to Start Without Upstream Sprint |
|---|---|
| Product Sprint | Personas OR problem statement with user context |
| Dev Sprint | PRD + feature specs + C2 diagram (or equivalent architecture documentation) |
| Data Sprint | Data contracts OR schema documentation + at least one event/API spec |
| Growth Sprint | Metrics definitions + access to data products OR raw analytics data |
| Design Sprint | Problem statement OR growth experiment results OR user feedback |

**Artifact import validation.** When a user brings external artifacts (not produced by a craft sprint), the receiving agent runs the same quality gates as for a standard handoff. If external artifacts don't meet format requirements, the agent helps the user transform them into the expected format before proceeding.

### 5.5 Sprint chain planning: the decision framework

Use this decision tree to determine the appropriate chain pattern:

```
START: What does the user have?
│
├── Nothing (new problem/feature)
│   └── Sequential: Design → Product → Dev → Data → Growth
│
├── Research/design artifacts only
│   └── Sequential from Product: Product → Dev → Data → Growth
│
├── Product specs (PRD, feature specs)
│   ├── Data requirements are independent of new engineering?
│   │   ├── Yes → Parallel: Dev + Data → Growth
│   │   └── No  → Sequential: Dev → Data → Growth
│   └── No data sprint needed?
│       └── Partial: Dev → Growth
│
├── Built system needing analytics
│   └── Partial: Data → Growth
│
├── Growth data showing problems
│   └── Feedback loop: Growth → Design → (appropriate chain)
│
└── Existing artifacts from outside the suite
    └── Import validation → enter at appropriate sprint
```

---

## 6. Anti-patterns

### 6.1 Implicit handoffs

**Description.** An agent acts on another plugin's artifacts without explicit user confirmation. For example, the engineering-lead agent reads a design artifact and begins generating code without the user approving a Design → Engineering handoff.

**Why it happens.** The agent's context window contains artifacts from multiple plugins (perhaps from a prior conversation), and the LLM generates a response that crosses plugin boundaries because it lacks awareness of domain ownership rules.

**Symptoms.** User discovers engineering decisions were made based on design artifacts they hadn't approved for handoff. Work products reference artifacts the user intended to revise before sharing downstream.

**Mitigation.** Every agent's system prompt must include explicit boundary constraints: "You operate exclusively within the [plugin] domain. You must not generate artifacts or make decisions that belong to [other plugin] without proposing and receiving user confirmation for a handoff." Additionally, tool access should be scoped per plugin—an engineering agent should not have write access to design artifacts.

### 6.2 Handoff bloat

**Description.** The sending agent includes every artifact produced during the sprint rather than curating the set to what the receiving agent actually needs. This is the agent equivalent of the microservices "chatty services" anti-pattern, where excessive communication creates overhead without proportional value.

**Why it happens.** The sending agent optimizes for completeness over relevance, or lacks a clear model of what the receiving agent requires.

**Symptoms.** The receiving agent's context fills with irrelevant material, reducing its effective reasoning capacity. Sprint initialization takes excessive time as the agent processes unnecessary artifacts. Token costs increase substantially—research shows multi-agent coordination can consume **15x the tokens** of single-agent operation, and handoff bloat amplifies this further.

**Mitigation.** Each handoff direction has a defined required/recommended artifact manifest (Section 2). Agents must curate against this manifest. Recommended artifacts are included only when they provide specific value for the receiving sprint's objectives. Internal working documents, draft iterations, and exploratory analysis stay within the source plugin.

### 6.3 Lost-in-translation

**Description.** Artifacts arrive at the receiving agent in a format it cannot parse or interpret correctly. The artifact technically exists but its content doesn't match the receiving agent's expected schema.

**Why it happens.** Source and target plugins evolve independently, and format expectations drift. A design agent might produce a journey map as freeform prose while the product agent expects structured Markdown with specific section headers.

**Symptoms.** The receiving agent misinterprets the artifact, generates work based on incorrect assumptions, or rejects the handoff entirely. This mirrors the "schema drift" problem in data engineering, where the implied semantics of a field change even though the structural schema remains valid.

**Mitigation.** The format validation quality gate (Section 4.3) catches structural mismatches. For semantic mismatches, each artifact type has a defined template with required sections and field semantics. Both sending and receiving agents validate against the same template. Breaking changes to artifact templates are versioned and communicated explicitly—following the same additive-only evolution strategy used for API versioning.

### 6.4 Sprint scope creep via handoffs

**Description.** A receiving sprint expands its scope to include work that belongs to the sending plugin's domain. For example, a Data Sprint receives event schemas from Engineering and begins redesigning the event architecture rather than building analytics pipelines.

**Why it happens.** The receiving agent identifies issues in the handed-off artifacts and attempts to fix them rather than flagging them back to the source plugin. This is the agent-level equivalent of the Team Topologies anti-pattern where teams with unclear ownership boundaries absorb responsibilities that don't belong to them, leading to **cognitive load overflow**—a problem that costs organizations an estimated $322 billion annually in lost productivity.

**Symptoms.** Sprint duration exceeds estimates. The receiving agent produces artifacts that duplicate or contradict the source plugin's work. The user loses track of which plugin owns which decisions.

**Mitigation.** Each agent's sprint scope is defined at initialization and bounded by the handoff artifact manifest. If a receiving agent identifies issues in source artifacts, the correct action is to surface them to the user with a recommendation to re-engage the source plugin—not to fix them unilaterally. The response template: "I've identified [issue] in the [artifact] received from [source-agent]. This is outside my sprint scope. Would you like to send feedback to [source-agent] or proceed with a workaround?"

### 6.5 Circular handoffs

**Description.** Sprint chains enter infinite loops where the output of one sprint triggers another, which eventually triggers the original, with no convergence.

**Why it happens.** Feedback loops (Section 5.3) lack explicit convergence criteria. Growth Sprint finds a problem, triggers Design Sprint, which triggers Dev Sprint, which triggers Data Sprint, which triggers Growth Sprint, which finds the same problem again.

**Symptoms.** The user experiences déjà vu—the same issues keep surfacing across sprint cycles. Token and time costs accumulate with diminishing returns. This is the strategic equivalent of the "delegation ping-pong" observed in CrewAI's hierarchical mode, where agents cyclically reassign tasks without resolution.

**Mitigation.** Every feedback loop must declare: (1) a **convergence metric** with a target value, (2) a **maximum iteration count** (default: 3 cycles), and (3) an **escalation action** if convergence is not reached (typically: present findings to user and ask for strategic direction rather than continuing to iterate). The sprint chain planner tracks cycle count and enforces the maximum.

---

## 7. Templates

### 7.1 Handoff message templates

**Design → Engineering handoff:**

```markdown
## Handoff Proposal: Design → Engineering

**Sprint context:** Completed a Design Sprint exploring [feature/module
name] for [municipality type/size]. Focused on [primary user role] workflows
for [domain area, e.g., permit processing, public records, code enforcement].

**Artifacts ready for handoff:**
1. C1 System Context Diagram — Structurizr DSL — v[X.Y] — complete
2. C2 Container Diagram — Structurizr DSL — v[X.Y] — complete
3. UI Prototypes ([N] screens) — Markdown component specs — v[X.Y] — complete
4. Design Tokens — JSON (Style Dictionary) — v[X.Y] — complete
5. Journey Maps — Markdown — v[X.Y] — recommended artifact

**Summary of key decisions:**
[Architecture style chosen and why. Key integration points with external
municipal systems. Primary interaction patterns and accessibility
requirements.]

**Known gaps or risks:**
[Any unresolved design questions. External system APIs not yet confirmed.
Accessibility edge cases requiring engineering input.]

**Recommended next steps for engineering-lead:**
[Suggested implementation sequence. Components with highest user impact.
Performance considerations for municipal network constraints.]

---
Should I hand off these artifacts to engineering-lead?
```

**Engineering → Data handoff:**

```markdown
## Handoff Proposal: Engineering → Data

**Sprint context:** Completed a Dev Sprint implementing [feature/module].
System emits [N] event types across [N] services. API surface includes
[N] endpoints relevant to analytics.

**Artifacts ready for handoff:**
1. Data Contracts (ODCS) — YAML — v[X.Y.Z] — complete
   - [List each contract: entity name, event count, field count]
2. Event Schemas (AsyncAPI) — YAML — v[X.Y.Z] — complete
   - [List each event topic]
3. API Specifications (OpenAPI) — YAML — v[X.Y.Z] — complete
   - [List key endpoints]

**Summary of key decisions:**
[Event sourcing vs. CRUD decisions. Schema evolution strategy chosen.
Data retention requirements for regulatory compliance.]

**Known gaps or risks:**
[Events that may change in next iteration. Fields marked as optional
that may become required. External system data quality concerns.]

**Recommended next steps for data-architect:**
[Priority data products to build. Suggested materialized views.
Compliance reporting requirements with state deadlines.]

---
Should I hand off these artifacts to data-architect?
```

### 7.2 Artifact packaging checklist

Use this checklist before proposing any handoff:

```markdown
## Pre-Handoff Checklist

### Completeness
- [ ] All required artifacts for this handoff direction are present
- [ ] Each artifact has a version number
- [ ] Each artifact has been validated against its format schema
- [ ] No placeholder or TODO content remains in required sections

### Cross-Reference Integrity
- [ ] Entities referenced across artifacts are consistent (same names,
      same types, same relationships)
- [ ] Container/service names in diagrams match names in specs
- [ ] Metrics reference fields that exist in data contracts
- [ ] User stories trace to feature specifications

### Dependency Tracking
- [ ] Upstream artifact versions are recorded in the handoff package
- [ ] Any version divergences from upstream are documented
- [ ] Breaking changes from upstream have been addressed or noted

### Packaging
- [ ] Handoff package metadata is complete (id, source, target,
      timestamp, sprint_id)
- [ ] Checksums are computed for all artifacts
- [ ] Version pins are set to true for all artifacts
- [ ] Partial handoff notices included if applicable
- [ ] Notes field describes key changes and context for the
      receiving agent

### User Communication
- [ ] Handoff message follows the template for this direction
- [ ] Summary accurately reflects the sprint's key outcomes
- [ ] Known gaps and risks are honestly disclosed
- [ ] Recommended next steps are actionable and specific
```

### 7.3 Sprint chain planning template

```markdown
## Sprint Chain Plan: [Feature/Module Name]

**Goal:** [One-sentence description of the end-state this chain achieves]

**Chain pattern:** [Sequential / Parallel / Feedback Loop / Partial]

**Entry point:** [Which sprint starts the chain and why]

### Sprint sequence

| Order | Sprint Type | Input Artifacts | Output Artifacts | Est. Duration | Dependencies |
|-------|------------|-----------------|------------------|---------------|--------------|
| 1 | [Type] | [List or "User-provided"] | [List] | [Hours] | None |
| 2 | [Type] | [List — from sprint 1] | [List] | [Hours] | Sprint 1 complete |
| 3 | [Type] | [List — from sprint 2] | [List] | [Hours] | Sprint 2 complete |

### Parallel branches (if applicable)

| Branch | Sprints | Sync Point | Sync Condition |
|--------|---------|------------|----------------|
| A | [Sprint 2a] | After Sprint 2a + 2b | Both complete |
| B | [Sprint 2b] | After Sprint 2a + 2b | Both complete |

### Feedback loop parameters (if applicable)

| Parameter | Value |
|-----------|-------|
| Convergence metric | [e.g., "Permit processing time < 24 hours"] |
| Measurement method | [How the metric is evaluated] |
| Maximum iterations | [Default: 3] |
| Escalation action | [What happens if convergence is not reached] |

### Risk factors

- [Risk 1: description and mitigation]
- [Risk 2: description and mitigation]
```

### 7.4 Cross-plugin dependency matrix

This matrix tracks which artifacts each plugin produces and which plugins consume them. Use it to identify handoff paths and dependency chains.

```
                        CONSUMERS
                 ┌─────────┬─────────┬─────────┬─────────┬─────────┐
                 │ Design  │ Product │  Engg   │  Data   │ Growth  │
    ┌────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
    │ Design     │    —    │Personas │C1/C2    │         │         │
P   │            │         │Journeys │UI specs │         │         │
R   │            │         │HMW stmts│Tokens   │         │         │
O   ├────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
D   │ Product    │         │    —    │PRD      │         │         │
U   │            │         │         │Features │         │         │
C   │            │         │         │ADRs     │         │         │
E   │            │         │         │OKRs     │         │         │
R   ├────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
S   │ Engineering│         │         │    —    │Contracts│         │
    │            │         │         │         │Events   │         │
    │            │         │         │         │API specs│         │
    ├────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
    │ Data       │         │         │         │    —    │Metrics  │
    │            │         │         │         │         │Cohorts  │
    │            │         │         │         │         │Features │
    ├────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
    │ Growth     │Exper.   │         │         │         │    —    │
    │            │results  │         │         │         │         │
    │            │Friction │         │         │         │         │
    │            │rpts     │         │         │         │         │
    └────────────┴─────────┴─────────┴─────────┴─────────┴─────────┘
```

**Reading the matrix:** Rows are producers; columns are consumers. Each cell lists the artifact types that flow from the row-plugin to the column-plugin. Empty cells indicate no direct handoff path exists between those plugins. The matrix reveals that Engineering is the primary artifact producer (consumed by Data), while Growth is the primary feedback producer (consumed by Design, closing the loop).

**Dependency chain tracing.** To trace the full dependency chain for any artifact, follow the matrix from left to right: Design → Product → Engineering → Data → Growth → Design. Any artifact produced by a downstream plugin carries transitive dependencies on all upstream artifacts in the chain. When an upstream artifact changes, the dependency matrix identifies which downstream consumers may be affected and need a re-handoff.

---

## Conclusion

The cross-plugin handoff system is our coordination backbone. Three design decisions make it work: **explicit user confirmation at every boundary** prevents autonomous agents from crossing domain lines without human judgment, **version-pinned artifact packages** create immutable snapshots that decouple sprint execution from upstream evolution, and **automated quality gates** catch completeness, format, and consistency errors before they propagate downstream.

The most critical operational insight is that handoffs are expensive. Each one introduces latency, potential information loss, and coordination overhead. The sprint chain planning framework should be used to minimize unnecessary handoffs—parallel initiation reduces sequential bottlenecks, partial chains skip irrelevant sprints, and feedback loops with explicit convergence criteria prevent infinite cycling.

For the engineering-lead agent specifically: your plugin sits at the center of the dependency chain. You consume the highest-volume inputs (PRDs, feature specs, C2 diagrams from Product; C1/C2 diagrams and UI specs from Design) and produce the most structurally complex outputs (data contracts, event schemas, API specifications for Data). The quality of your outbound data contracts directly determines whether the Data Sprint succeeds or stalls. Invest disproportionate effort in the Engineering → Data handoff—validate ODCS schemas, ensure AsyncAPI specs parse cleanly, and cross-reference every event in your contracts against the C2 container diagram before proposing the handoff.