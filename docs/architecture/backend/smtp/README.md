- **Status:** planned
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** design

> **Placeholder (`[PLACEHOLDER]`):** SMTP relay design is deferred until after Task 4 and our dedicated SMTP sidecar authentication decision.

# SMTP Relay Architecture

## Planned Scope

- Process isolation and sidecar boundary (`Postfix` vs. `Haraka` vs. lightweight Python/Node relay)
- Authenticating SMTP sessions using workspace `ApiKey` (`lk_live_` / `sending_access`)
- Envelope verification, MIME parsing, attachment caps, and forwarding to Django's internal send path
- Per-tenant rate limiting, recipient caps, and TLS certificate lifecycle

## Open Questions

1. **Sidecar technology choice:** Should we run `Haraka` (JavaScript plugin hooks), `Postfix`, or a small custom relay alongside Django rather than writing SMTP handling inside Django itself? *(Rationale: Plunk needed direct DB access plus HTTP forwarding, whereas an explicit sidecar choice affects TLS handling, memory usage, and auth hook simplicity.)*
2. **Authentication mechanism (HTTP internal check vs. shared DB):** Should the SMTP sidecar verify credentials and verified sender domains via a Django internal API endpoint instead of Plunk's pattern of giving the SMTP server direct PostgreSQL credentials? *(Rationale: Keeping database credentials confined to Django protects schema encapsulation and avoids duplicating hashed-key verification logic.)*
3. **Relay handoff protocol:** After SMTP `DATA` parsing, should the sidecar call public `/v1/emails` over internal HTTP or enqueue a validated payload cleanly via an internal endpoint? *(Rationale: Routing every send through one canonical validation and quota-reservation path prevents quota or suppression bypasses.)*
4. **MIME header & body normalization bounds:** Which custom headers should be forwarded vs. stripped, and what recipient/subject/size ceilings match SES and workspace billing rules? *(Rationale: Unbounded headers or large SMTP attachments can crash parsers or trigger SES rejections.)*
5. **TLS automation & port `465`/`587` termination:** How will certificates be provisioned and hot-reloaded in production without baking Traefik-specific `acme.json` assumptions into the relay? *(Rationale: Reliable implicit TLS on `465` and `STARTTLS` on `587` are required by standard client libraries and mailers.)*

This document will be promoted to `draft` when: Task 4 is complete and the SMTP sidecar technology and authentication boundary decision is made.
