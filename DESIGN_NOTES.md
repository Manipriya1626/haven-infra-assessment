# Design notes

## B1. Cost check and idempotency

The idempotency key for a finding is the exact Terraform resource address
(`resource_changes[i].address`) within one input plan. This includes the module
path and instance index. Each call starts with an empty set of failing addresses
and sorts it before returning. A duplicate failing address appears once.
A passing entry cannot erase a failure for the same address.

There is no persistent "already checked" flag. Every invocation reads the current
plan, so replacing a file at the same path takes effect immediately. An unchanged
plan produces identical output and exit status. The CLI returns 0 for a clean
plan, 1 for violations and 2 for an input error.

I use key presence for both decisions. A null `tags` still makes a resource
taggable. If `tags_all` exists, its value wins even when empty or null. Falling
back on a false value could accept a tag absent from the effective set.

## B1. Report ownership

The caller supplies the authenticated manager and trusted report and relationship
records. The check follows the tenant's current property because the data model
has no ownership history. Missing or duplicate links deny access, even if the
first record would grant it. A move can change who sees earlier reports. A policy
based on the original owner would require storing ownership at screening time.
