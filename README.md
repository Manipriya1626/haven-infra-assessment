# Haven Platform Infrastructure Assessment

Haven is a multi-tenant real estate platform.

## Domain model

```
LandlordAccount  (the billing unit)
  └── Property
        └── Tenant
              └── ScreeningReport  (SSN, credit score)

PropertyManager  (scoped to exactly one LandlordAccount)
```

A `LandlordAccount` is the billing unit. Every property, every tenant, every report underneath
it rolls up to exactly one. A `PropertyManager` is scoped to exactly one `LandlordAccount` and
everything under it.

This codebase currently tags and checks access using whatever ID happened to be on hand when
each piece was written. That reflects how it was built, not a spec to replicate.

## Setup

Use this repository as a template, create your own repository from it, and push your work there.
Pushing runs the checks in `.github/workflows/verify.yml`.

You need:

- Python 3.11 or newer
- Docker, `kubectl` and [`kind`](https://kind.sigs.k8s.io/) for B0 (on Windows, use WSL or Git
  Bash)

```bash
python3 -m venv .venv && source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest
```

## B0. Verify the photo API

Run `./scripts/verify_b0.sh` for the automated check. The script uses a
temporary port-forward on localhost:18080 and closes it on exit.

For a manual check, run these commands in the first terminal. Skip cluster
creation if `haven` already exists. Check that the active context is
`kind-haven` before applying the manifests.

```bash
kind create cluster --name haven
kubectl config current-context
docker build -t haven/photo-api:dev service/
kind load docker-image haven/photo-api:dev --name haven
kubectl apply -f k8s/
kubectl -n haven rollout status deploy/photo-api --timeout=120s
kubectl -n haven get pods
kubectl -n haven port-forward svc/photo-api 8080:80
```

Wait for `Forwarding from 127.0.0.1:8080 -> 8080`. Keep the first terminal
running and open a second terminal for the requests.

```bash
curl -i localhost:8080/
curl -i localhost:8080/healthz
curl -i localhost:8080/ready
```

All three requests should return HTTP 200. The first should include
`max_upload_mb` and `region`. If curl reports error 7, check that the
port-forward is still running on 8080. Press Ctrl+C in the first terminal
when you finish.

## What not to modify

`app/seed_data.py`, `app/models.py`, `fixtures/plan.json` and everything under `service/`. The
assignment's checks assume these are unchanged. Do B0 by changing `k8s/` only.

## Running the checks

| Task | Command or evidence |
| --- | --- |
| B0 | `./scripts/verify_b0.sh` on a local kind cluster. See [diagnosis](B0.md) and [terminal output](TERMINAL_LOG.md). |
| Product questions | [ASK.md](ASK.md) |
| B1 access and cost checks | `python -m pytest -q tests/test_access_control.py tests/test_cost_tag_check.py` |
| B2 MCP integration | `python -m pytest -q tests/test_mcp_server.py` |
| Design decisions | [DESIGN_NOTES.md](DESIGN_NOTES.md) |

Run `python scripts/cost_tag_check.py fixtures/plan.json` from the repository
root. The supplied fixture intentionally exits with code 1 and prints three
addresses.

```text
aws_lambda_function.mls_feed_sync
aws_s3_bucket.listing_media
aws_s3_bucket.scratch
```

## Local MCP server

With the Python environment active, configure a stdio client to start
`python -m mcp_server` in the repository root. Call `check_plan` with
`{"plan_path": "fixtures/plan.json"}`. The result contains the same three
addresses in `missing_addresses`. For other plans, set `HAVEN_PLAN_DIR` to
a dedicated directory and supply an absolute path to a JSON file inside
it. The server accepts files up to 10 MiB.

## Recording

[Watch the Haven assessment recording on Google Drive](https://drive.google.com/file/d/1tokB7eitcUiRECQYdrJznkjVJKi7ht7K/view?usp=sharing)
