# Haven assessment conversation

Selected excerpts from the working session with Codex. The assignment text is
abridged. The technical results below are from the local Docker and kind runs.

## Initial prompt

> check we need to do a tak which i ll give u below first understand the task check the code very minutely and then we need to do it in chucks part by part with proper testing in docker at everypoint dont use em dash also everything u need to check and verify dont assume any things always test and then update the code worke very deeply and carefully

> plan firt wht needs to do in shrot and crsip thens atrt work

## Codex plan

> 1. Inspect the code, tests, and local tools. Run the baseline in Docker.
> 2. Reproduce B0 on kind, capture evidence, and test each fix.
> 3. Complete `ASK.md` before B1. Test access control and cost tagging separately.
> 4. Build and test the MCP tool, then verify the full submission and commit history.

## B0

Prompt excerpt

> Change k8s/ only; do not change anything under service/.

Codex

> The original manifests reproduced three failures on kind. Both probes hit a 404, the service account received a 403 reading `haven-config`, and the Service forwarded to port 8081 while the app listened on 8080.

> The pod reached `1/1 Running` after the permission and probe fixes. The Service still failed until I changed its target port to 8080. Both port forwarding and an in-cluster request through Service DNS now return the expected JSON.

## B1

Prompt excerpt

> Part 2: generic per-resource parsing, not hardcoded to the example resources in the fixture. Check it by editing a copy of the plan fixture and re-running.

Codex

> All eight access tests failed against the stub and passed after implementation. I also tightened one test so a non-manager is denied even when their account ID matches the property.

> All 29 B1 tests pass in Docker. The fixture produced three violations on both runs. A corrected copy passed twice, then a duplicated DynamoDB entry produced one finding per run.

### Test review by Codex

The initial non-manager test changed the property's account to a blank string
for every actor. That could hide an authorization mistake because an ordinary
property object would fail the account comparison anyway. The revised test
uses the original property as the actor with the original records. Its account
matches, so the role check has to reject it. The blank-account case is separate.

## B2

Prompt excerpt

> It takes a path to a plan file and returns which resource addresses are missing the tag, not just an exit code.

Codex

> The MCP integration test passed. A real client discovered exactly one tool and received all three addresses. The server rejected traversal, an escaping symlink, malformed JSON, and an oversized file.
