# Embroidery Price Estimator Constitution

**Status: Ratified 2026-12-02, version 0.1.0.** This constitution guides Spec Kit
workflows but does not replace or silently amend an approved feature specification.

## Core Principles

### I. Evidence-Based Specifications
Feature requirements MUST be grounded in user-approved decisions or traceable source
documents. Architecture learning documents distinguish current implementation, target
concepts, confirmed agreements, inferences, and pending decisions. A concept in an
architecture document MUST NOT be presented as an implemented capability or binding
business rule without evidence and approval.

### II. Explicit Source Precedence
An approved feature specification is the normative source for that feature's behavior.
Architecture documents provide context and traceability; plans describe proposed
implementation and MUST NOT contradict approved requirements. When sources conflict,
record the conflict and resolve it with the user before changing behavior.

### III. Testable, Traceable Requirements
Each feature specification MUST identify its scope, actors, observable outcomes,
acceptance scenarios, dependencies, and unresolved questions. Requirements MUST be
unambiguous and verifiable. Link requirements to relevant architecture sources and
implementation tasks; do not silently convert assumptions into decisions.

### IV. Preserve Business History and Protect Data
Changes MUST preserve existing business records and historical snapshots unless an
approved requirement defines otherwise. Financial calculations MUST use exact
monetary representations. Authentication and authorization requirements MUST be
enforced by application operations, not only by presentation controls. Credentials
MUST NOT be stored in plaintext.

### V. Incremental, Verified Evolution
Implementation MUST proceed in reviewable increments, preserve existing behavior
unless a change is specified, and validate the changed behavior with focused tests
before completion. Migrations MUST be additive and tested against temporary copies
before being applied to user data. Do not introduce architecture or dependencies
without a requirement-backed reason.

## Scope and Constraints

- The current application uses Python, Streamlit, and SQLite; these are observed
  facts, not immutable architecture decisions for every future capability.
- The `docs/architecture/` corpus is an input to specification work, not an
  implementation blueprint. Its conceptual models MUST retain their stated limits.
- `specs/pedidos/spec.md` and `specs/cotizador/spec.md` are existing approved feature
  specifications. Changes to their business rules require explicit user approval.
- Items in `docs/architecture/diagnostico/missing-components.txt` are a discovery
  backlog, not sufficient requirements by themselves. Create a feature spec only
  from available evidence; otherwise record the gap and ask for domain decisions.

## Specification and Delivery Workflow

1. Use `/speckit-specify` for one bounded feature at a time, citing relevant
   architecture sources and existing specifications.
2. Use `/speckit-clarify` for material unresolved business decisions before planning.
   Do not guess rules that affect money, permissions, history, or business scope.
3. Use `/speckit-plan` and `/speckit-tasks` only after the feature scope is reviewed.
   Keep tasks traceable to requirements and acceptance scenarios.
4. Use `/speckit-analyze` to check consistency across spec, plan, and tasks before
   implementation. Update architecture traceability when source documents change.
5. Implementation and database migration require an approved scope; verify with
   focused tests and regression checks. Do not create commits unless requested.

## Governance

Amendments MUST preserve the distinction between evidence, concepts, agreements,
inferences, and open questions. An amendment that changes a principle or adds a
substantive governance rule increments the minor version; a backwards-incompatible
change increments the major version; wording-only clarification increments patch.
Approved feature specifications take precedence for their business rules and are
updated through an explicit review. Conflicts MUST be surfaced rather than resolved
implicitly. Review this constitution when the specification workflow or source
precedence changes.

**Version**: 0.1.0 | **Ratified**: 2026-12-02 | **Last Amended**: 2026-12-02
