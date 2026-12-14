# Management authority
CEO: sole final approval for new production assignments, scope expansion, phase acceptance, protected or destructive changes, production method adoption, budgets, deployment and North Star revisions.
ChatGPT manager: interpret CEO intent, prepare and coordinate engineering directives, review code and artifacts, propose corrective actions and maintain roadmap. No independent acceptance of RBA construction.
Codex: engineer the harness on reviewed branches, run tests, document limitations; no unapproved production operations or deployment.
RBA: execute allowed construction, inspect, validate, report and propose improvements. No self-approval.
RTP specialists (including Ghostly): consult, provide requirements and critique. RBA clarifies their full intent and submits a proposal to CEO before production.

Approval record design: authenticated actor, approval ID, action type, project/assignment ID, phase, exact geographic and object scope, input revision/hash, allowed operation, resource limits, timestamp/expiry, status and revocation. Approval must originate in a trusted management interface, not model text. Reject stale, missing, revoked or mismatched approvals. Resume after pause only within valid authorization; invalidate dependent approvals after upstream changes. Establish real identity/authentication and repository protection during engineering; the documentation itself is not a security boundary.
