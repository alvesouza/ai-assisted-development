---
name: secreview
description: Security and regulatory review — threat modeling, injection, authn/authz,
  crypto, secrets, supply chain, plus obligations for personal and payment data (GDPR,
  LGPD, PCI DSS, HIPAA, SOX). Use when reviewing security-sensitive changes, threat
  modeling a design, or asking whether something is safe to ship.
---

# Security review

Read `rules/appsec.md` and `rules/security.md`. Add `rules/security-compliance.md`
when personal, payment, or health data is involved, and `rules/memory-safety.md` for
C/C++/`unsafe` Rust/FFI.

Delegate the review itself to the `security-reviewer` agent — it is read-only by
construction, which is a stronger guarantee than an instruction not to edit.

## Choose the mode

| Situation | Do this |
|---|---|
| Reviewing a diff or PR | `security-reviewer` on the diff range; see `/pr-review` to combine with other passes |
| Designing something new | Threat model first (below), then review the implementation |
| "Are we compliant with X?" | Obligation → control mapping (below). Engineering controls only; scope is counsel's call |
| Incident or suspected vuln | Contain first, then scope, then review. Do not start with a code read |

## Threat modeling a design

Shostack's four questions, in order:

1. **What are we building?** A data-flow diagram with trust boundaries drawn — external
   users, services, data stores, and every boundary crossing. Do not skip the drawing;
   threats live on the boundaries and prose hides them.
2. **What can go wrong?** STRIDE per element. Spoofing, Tampering, Repudiation,
   Information disclosure, Denial of service, Elevation of privilege.
3. **What are we going to do?** Per threat: mitigate, eliminate, transfer, or accept —
   accepted risks get a named owner and a date.
4. **Did we do a good job?** Does every threat have a disposition; is every mitigation
   actually implemented and tested?

Store it in `docs/threat-models/<system>.md`. Update it when the boundaries move, which
is what makes it a living control rather than a launch artifact.

## Obligation → control mapping

Work from the data, not from the statute. Ask what categories the change touches, then
apply the controls; do not attempt to interpret the law.

| Data touched | Controls to verify in the diff |
|---|---|
| Any personal data | In the inventory · lawful basis recorded · retention set · deletion propagates to every sink · not in logs/URLs/telemetry |
| EU or Brazil subjects | Access/portability/erasure paths exist · consent versioned and revocable · residency and transfer mechanism explicit |
| Payment card | PAN masked or tokenized · CVV never stored post-auth · scope segmented · no card data in logs |
| Health (US) | Minimum-necessary access · audit controls · BAA covers the processor |
| Financial reporting | Change management, segregation of duties, immutable audit trail |
| Trading systems | Clock sync monitored · pre-trade risk checks · kill switch · order records retained (`quant-execution.md`) |

Every one of these is checkable in a diff. "Is the company GDPR compliant" is not, and
is not yours to answer — say so and review the controls.

## Reporting

Format per `rules/code-review.md`: `file:line`, claim, concrete attack path, severity,
confidence, rule citation. Report everything that survives verification, including
uncertain findings, and state what you could not assess.

Never include a working exploit payload. Never read secrets into context — reference
them by name.

## Escalation

Stop and escalate to a human rather than continuing: active exploitation, exposed
production credentials, personal data already leaked, or a finding that implies a
notification deadline has started. Speed matters more than a complete report.
