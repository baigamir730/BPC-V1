# Deploy Kenz EPM online — Supabase (DB) + Render (API/frontend)

Architecture chosen: **Supabase Postgres** holds the data; the **FastAPI** backend (which also
serves the React frontend, same-origin) runs on a free Python host; the frontend needs no separate
deploy. End result: one public URL.

```
 Browser ──> Render (FastAPI: serves frontend + /api) ──> Supabase Postgres
```

---

## Step 1 — Create the Supabase database

1. Create a project at **app.supabase.com** (pick a region near you; save the DB password).
2. Open **SQL Editor → New query**, paste **`supabase/migrations/0001_schema.sql`**, **Run**.
3. New query again, paste **`supabase/migrations/0002_seed.sql`**, **Run**.
4. Verify: `select count(*) from kenz.account;` → **49**, and `select code from kenz.entity;` → 8 rows.

> Everything lives in the **`kenz`** schema. RLS is left off — only the backend connects, using the
> connection string, so the database isn't exposed publicly.

## Step 2 — Get the connection string

Supabase → **Project Settings → Database → Connection string → URI**, and pick the **Connection
pooler** (host `...pooler.supabase.com`, port **6543** — best for hosted apps). It looks like:

```
postgresql://postgres.<ref>:<DB-PASSWORD>@aws-0-<region>.pooler.supabase.com:6543/postgres
```

Keep this secret — it's the whole DB. You'll paste it into the host as `DATABASE_URL` (Step 4).

## Step 3 — Put the code on GitHub

```powershell
cd C:\Users\amir.baig\Downloads\BPC\kenz-epm-replica
git init
git add .
git commit -m "Kenz EPM replica — Supabase + FastAPI"
# create an empty private repo on github.com, then:
git remote add origin https://github.com/<you>/kenz-epm.git
git branch -M main
git push -u origin main
```

## Step 4 — Deploy the backend (serves API + frontend)

**Render (free):** render.com → **New → Blueprint** → select the repo (it reads `render.yaml`).
When it asks for env vars, set **`DATABASE_URL`** = the pooler URI from Step 2. Deploy.
(Railway/Fly work too — use the `Dockerfile`; set the same `DATABASE_URL`.)

On boot the log prints `[db] Supabase Postgres connected.` — now the API serves **live Supabase data**.
If `DATABASE_URL` is unset it transparently falls back to the built-in seed, so it never hard-fails.

## Step 5 — Open it

Visit the Render URL (e.g. `https://kenz-epm.onrender.com`). The real Kenz EPM UI loads, you sign in
with any credentials, and every screen reads from your Supabase tables.

---

## Optional — host the frontend separately (Firebase Hosting)

Not required (the backend already serves it), but if you want a CDN front:

1. The frontend calls **relative `/api/*`**, so a separate host must proxy `/api` to the backend.
   On **Firebase Hosting**, add to `firebase.json`:
   ```json
   { "hosting": {
       "public": "frontend",
       "rewrites": [
         { "source": "/api/**", "run": { } },
         { "source": "/api/**", "destination": "https://<your-render-url>/api/:splat" },
         { "source": "**", "destination": "/index.html" }
   ] } }
   ```
   (simplest: use the single-rewrite form proxying `/api/**` to the Render URL, `**` → `/index.html`.)
2. `firebase deploy --only hosting`. Keep the backend on Render for the API + DB.

Given the same-origin simplicity, I recommend **skipping this** unless you specifically need Firebase.

---

## What's wired to the database

Reads from Supabase: entities, currencies, FX rates & config, periods, flows, versions, groups,
chart of accounts, the consolidated grid, monitor + data locks, ICMR, elimination rules/vouchers/UPII,
users, roles, workflow templates, journals, API keys, webhooks.
Writes to Supabase: journals, data locks, API keys, webhooks.
Computed endpoints (dashboard KPIs, consolidation run, statements, zakat) currently return the
reconciled figures; in a full build these become SQL aggregations over `grid_value`/`trial_balance`.

## Make the dataset byte-exact (still open)
The `grid_value.entities` per-entity split and the audit ledger are reconstructed. To replace them
with exact values, approve the API harvest (or send the DuckDB backup) and I'll regenerate
`0002_seed.sql`, then you re-run it in the SQL Editor.
