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

## B2. MCP wrapper

The official MCP Python SDK serves one tool, `check_plan`, over stdio. The
client starts a local process, so this use case needs no network listener.
The CLI and the tool call the same parser. Only the CLI prints findings.
The tool returns a structured `missing_addresses` list, leaving stdout for
protocol messages.

The client controls the path and the plan contents. The server resolves
paths, including symlinks, and only accepts regular `.json` files under
the configured directory. The default is the repository's `fixtures/`.
The operator can set `HAVEN_PLAN_DIR` at launch. Relative paths use the
server's working directory. No AWS credentials or Terraform subprocess
are needed.

The size limit is 10 MiB per request. The server reads at most one byte
beyond the limit to detect oversize input. It parses JSON as data, checks
the resource change structure and returns tool errors without including
file contents or local paths. A clean plan returns an empty list. The
addresses themselves come from the plan and should be displayed as data.

This is an application-level path check. The process retains the operating
system permissions of the user who launched it. Use a dedicated read-only
plan directory whose files and symlinks cannot be changed by an untrusted
writer during a request.
