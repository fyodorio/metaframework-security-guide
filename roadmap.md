# Project Roadmap

This roadmap describes the first twelve months of work toward a maintained, evidence-led security guide for sites and applications built on metaframeworks. Phases are relative rather than dated; the first is complete.

## Operating principles

- Treat the guide as a narrowing of existing OWASP guidance — ASVS and WSTG first, then the Top 10, API Security Top 10, and Client-Side Security Risks — to the boundaries metaframeworks obscure. It is not a standard, a ranking, or a competing list.
- Do not order or rank the risk areas until reviewed practitioner data justifies it, and say so if it never does.
- Make area boundaries, checklist mappings, evidence, decision records, source attribution, and release criteria public.
- Use a risk-based approach: consider assets, data sensitivity, application exposure, threat actors, deployment model, and business impact before selecting controls or testing depth.
- Prefer repeatable security activities: threat modeling, secure design review, code review, composition analysis, dynamic testing, and operational monitoring.
- Seek practical input from application developers, framework maintainers, security researchers, platform providers, and users of affected frameworks.

## Months 1–3: Establish the foundation

The foundation is published and now needs maintaining rather than writing: the risk areas, source catalog, roadmap, contribution process, and documentation license; the [verification checklist](checklist.md), with items for every risk area, each mapped to ASVS 5.0 and WSTG; the living mapping from each area to CWEs and adjacent OWASP projects in the [OWASP mapping](mapping.md); the inclusion and exclusion decisions in [Covered elsewhere](covered-elsewhere.md) and the [evidence ledger](data/evidence.toml); and the review model for an application in the [index](index.md#applying-the-guide-within-an-application-security-program).

## Months 4–6: Establish the evidence model

Publish a data-call specification and a contributor-friendly evidence template. Do not publish numeric incidence, prevalence, or weighted ranking claims until the method, collection window, coverage, and limitations are documented. Record findings against checklist item IDs, so the data shows which checks find real problems and which are never exercised.

For each assessed application and reporting period, collect anonymized and deduplicated information about:

1. framework, major version, router and rendering modes, adapter, hosting model, and shared-cache presence;
2. number of applications tested and whether each mapped CWE was observed at least once;
3. assessment coverage for each risk area and checklist item, so "not observed" is not interpreted as "not tested";
4. finding source, such as design review, code review, SAST, SCA, dynamic testing, bug bounty, incident response, or framework advisory;
5. validated CWE, CVE/GHSA, CVSS, exploit prerequisites, affected request variants, and remediation state where available; and
6. a minimal de-identification model that does not collect secrets, customer data, exploit payloads, or unnecessary organization identifiers.

Define normalization rules for duplicate findings, affected versions, multi-CWE findings, and framework vulnerabilities that require application-specific preconditions. Define a review process for source quality, reproducibility, and conflicting classifications.

## Months 7–9: Validate with practitioners

Run a structured public review of the risk areas, checklist, and evidence model. Seek examples from multiple framework families and deployment patterns, including self-hosted Node servers, serverless/edge adapters, static generation, hybrid rendering, shared CDNs, and multi-tenant applications.

Prioritize gaps that are difficult to capture through automated testing:

- authorization decisions spanning pages, loaders, actions, data transports, islands, and middleware;
- serialization and server-to-client data exposure;
- cache-key and response-variant behavior across framework and CDN boundaries;
- business workflow abuse, concurrency, and cost amplification; and
- observability, endpoint inventory, and operational control failures.

Publish a review summary describing accepted, rejected, deferred, and unresolved proposals with rationale.

## Months 10–12: Prepare the first revision

Use reviewed evidence to revise area definitions, checklist items and their ASVS/WSTG mappings, CWE mappings, representative evidence, and prevention guidance. If data quality permits, publish aggregate prevalence and coverage measures alongside their limitations; otherwise publish none and state why.

Issue a versioned release containing:

- the revised index, risk area pages, and verification checklist;
- an updated research and evidence appendix;
- documented methodology and data limitations;
- a summary of material changes since the prior release; and
- a maintenance plan for the next review cycle.

## Continuous work

Maintain a public backlog, respond to evidence and correction submissions, review new framework advisories, and publish periodic status updates. Track project health through meaningful indicators: contributor diversity, evidence quality, framework coverage, review turnaround, release cadence, and unresolved research gaps.

Advisory records change after this project cites them: identifiers are assigned, records propagate between databases, exploitation status becomes known, and links rot. Re-check cited evidence on a schedule rather than assuming a published citation stays accurate — `scripts/check-advisories.py` automates the detection, and the [maintenance guide](maintenance.md) defines the checks and cadence.

Use findings and feedback to improve the project's reusable guidance. The goal is not to maximize area count, checklist length, or vulnerability volume; it is to help teams apply the most useful controls at the right points in their software lifecycle.

## Adding or changing an area

The areas are not a fixed set, and their count is not a target. Every advisory the guide cites is assigned in the [evidence ledger](data/evidence.toml) to one primary area, to `elsewhere` with a reference to the guidance that owns it, or to `unclassified`. The build fails if a cited advisory has no entry, so the monthly sweep classifies each new advisory as it is added.

A new area is proposed when the `unclassified` entries, or the secondary assignments of existing ones, show a root cause that meets all three inclusion criteria in the [index](index.md#status-and-intended-use) — architecture-specific, evidenced in at least two metaframework families, and losing its "where" if folded into an existing OWASP category. Merging, splitting, or retiring an area follows the same test in reverse. Area and checklist identifiers are never reused; changes are recorded in the release notes with a mapping from old identifiers to new ones.

Proposals are made in an issue, collected between releases, and decided at the next versioned release rather than mid-cycle, so that monthly maintenance never moves evidence between areas on its own.

Two candidates are being watched:

- **AI-agent development surfaces**, such as development-server endpoints added for coding agents, currently under `MFS-TOOLCHAIN` with one record.
- **The deployed combination** of bundler, adapter, runtime, and operating system, currently a principle that applies across areas. It becomes an area only if it produces failures that no other area's root cause explains.

## Related documents

- [Index and risk areas](index.md)
- [Verification checklist](checklist.md)
- [OWASP mapping](mapping.md) and [Covered elsewhere](covered-elsewhere.md)
- [Contribution guidance](contributing.md)
- [Research references](references.md)
- [Maintenance guide](maintenance.md)
