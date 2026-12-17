# B1 questions for the product owner

| Question | Working assumption |
| --- | --- |
| Can a manager see reports across every property in their landlord account, or only assigned properties? | The account is the boundary. Any property in that account qualifies. |
| If a tenant moves, which account controls their existing reports? | Follow the tenant's current property. The model has no ownership snapshot from screening time. |
| What should happen when records give more than one possible owner? | Deny access until each link resolves to one record. Never pick an owner by list order. |
| Must a cost tag identify an existing account in a registry? | Check for a nonblank string only. There is no account lookup in this plan check. |
| How should we treat shared infrastructure and tags that are unknown until apply? | No shared-resource exemptions. If a taggable change lacks a visible nonblank account ID in its effective tags, flag it for review. |
