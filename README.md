# Kenz EPM — Local Replica

A working offline replica of **kenzepm.kenzaihub.io** (Financial Consolidation & Planning Suite, release 3.5.0).
It reuses the **original compiled React frontend** and serves it from a **rebuilt FastAPI backend**
seeded with the real demo dataset captured live (period 2026.P09, SAR).

Built: 2026-12-01. Verified running — the real UI logs in and renders the Executive Dashboard, grid,
monitor, FX, ICMR, statements, zakat, setup, modeler, workflows and security screens against this backend.

---

## Run it

```powershell
cd C:\Users\amir.baig\Downloads\BPC\kenz-epm-replica
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8800
```

Then open **http://localhost:8800** and sign in with **any username / any password**
(the replica accepts all logins and returns the demo `admin` / Super Administrator).

> Stop the server with Ctrl+C. Add `--reload` during development to pick up code edits automatically.

---

## What's inside

```
kenz-epm-replica/
├─ backend/
│  ├─ app.py        FastAPI app — 94 routes, full /api contract + SPA serving
│  ├─ seed.py       master data (entities, currencies, FX rates, periods, flows, versions, groups)
│  └─ seed_grid.py  the 49-account consolidated grid (real consolidated/local values)
├─ frontend/
│  ├─ index.html    original app shell
│  └─ assets/       original compiled bundle (index-*.js 260 KB, index-*.css 77 KB)
└─ README.md
```

## Stack

- **Backend:** Python 3.13 + FastAPI + uvicorn. In-memory seed + a tiny mutable store so
  create/delete/lock round-trip. (The original uses **DuckDB**; DuckDB's native extension is blocked
  by this machine's Application Control policy, so the replica uses plain Python structures — swap in
  DuckDB/SQLite where the policy allows. The data model is identical.)
- **Frontend:** the exact original React bundle, unmodified. It calls relative `/api/*`, so pointing it
  at this backend "just works".

## Implemented endpoints (faithful shapes)

Auth (`/api/auth/*`), `/api/health`, dashboard summary, monitor, grid (+ drilldown/consolidating/
comparative/export), ICMR, eliminations (rules/journals/upii/run/rollback), zakat (+ xbrl export),
statements (cashflow/OCI/equity/variance), FX (config/currencies/rates/sync/translate/simulate),
entities, setup (periods/groups/fs-items/flows/currencies/versions/dimensions/workspace),
consolidation run + carryforward, monitor lock + task execute (with the **ENTITY_LOCKED 409** gate),
journals (with balanced-lines validation), workflows (templates/instances/sla), model workbench
(simulate/validate/deploy), admin (users/roles/security-policy/sessions/audit/backups/tenants/
connectors + ping), api-console (keys/webhooks), AI copilot prompt. Any unlisted `/api/*` returns a
safe stub so the UI never hard-fails.

---

## Data completeness

Seeded from values captured live this session, so the headline numbers are **real** (revenue
123,058,200.29, net income 25,966,808.04, assets 236,873,547.32, zakat base 109,273,400.45, CTA
24,477.78, 5/6 validations, the 50,000.34 IC dispute, 7 elimination vouchers, etc.).

**RECON (reconstructed, not byte-exact):** the per-entity split inside each grid row (`entities{}`),
the 88-row audit ledger, and a few secondary lists. To make these 100% exact, either:

1. **Harvest the live API** — approve a short script that pulls every `GET /api/*` with your admin
   bearer token and writes `seed/*.json`. (This session's auto-guard blocked that token call; your
   explicit OK clears it.) — *fastest path to an exact copy.*
2. **Send the DuckDB backup** (Users & Security → Multi-Tenant & Backups → Download, ~12 KB). Note:
   DuckDB can't be read on this machine (blocked), so I'd convert it on a machine where it's allowed.

Tell me which and I'll make the dataset byte-exact.
