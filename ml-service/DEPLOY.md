# Deploying the Anantam ML service

The SvelteKit site runs on Vercel. This Python service (`ml-service/`) runs **separately**
on a container host, because its cheminformatics stack (RDKit, and optionally AutoDock
Vina + Boost) does not fit Vercel's serverless runtime. Once it is live, you point the
site at it with one environment variable.

## What the site actually needs

The site calls the service only for its **prediction boundary** (`src/lib/server/predict.ts`
→ `POST /predict/solubility`). That path needs just **RDKit** — fast and cheap. The heavy
docking endpoints (`/screen/*`) are **not** used at request time: the Target Network's
docking evidence is pre-computed and committed (see `pipeline/export_evidence.py`). So the
default deploy is the **lite image**.

| Image | Dockerfile | Endpoints | Build |
|---|---|---|---|
| **lite** (default) | `Dockerfile` | `/predict/*`, `/library/build`, `/leadopt/delivery`, `/health` | ~1 min, small |
| full | `Dockerfile.full` | all of the above **+ `/screen/*`** (Vina docking) | several min, large, needs more RAM |

On the lite image, `/screen/*` returns a clear **503** (not a crash). `GET /health` reports
`"tier": "lite"` or `"full"`.

## Deploy (Render, one click)

A blueprint is committed at the repo root: [`render.yaml`](../render.yaml) (lite image).

1. In Render → **New → Blueprint**, pick this GitHub repo. Render reads `render.yaml`,
   builds `ml-service/Dockerfile`, and deploys a web service named `anantam-ml`.
2. When it's live, open `https://<your-service>.onrender.com/health` — expect
   `{"ok": true, "rdkit": true, "tier": "lite", ...}`.

> Free Render dynos **sleep when idle**, so the first request after a lull cold-starts
> (~30–60 s). `predict.ts` waits 8 s then falls back to the local heuristic — correct and
> labeled, just not the service — so a cold start simply means one heuristic answer. For
> consistent service answers use a paid (always-on) plan.

## Deploy (any Docker host)

The image is plain Docker, so Fly.io, Railway, Google Cloud Run, or a Hugging Face Space
(Docker SDK) all work. The container reads `$PORT` (defaults to 8000):

```bash
cd ml-service
docker build -t anantam-ml:lite .
docker run -p 8000:8000 anantam-ml:lite
curl localhost:8000/health
```

For server-side docking, swap in the full image:

```bash
docker build -f Dockerfile.full -t anantam-ml:full .
```

## Point the site at it

In **Vercel → Project → Settings → Environment Variables**, add:

```
ADMET_SERVICE_URL = https://<your-service>.onrender.com
```

Redeploy the site (or push a commit). Done — the formulation engine's solubility now comes
from the service. The call is **server-side only** (SvelteKit server → service), so no CORS
configuration is required, and no secret is involved.

## Verify end to end

1. `GET https://<service>/health` → `rdkit: true`.
2. On the site, open a plant's **Formulate** view; the solubility input is now sourced from
   the service. It is still labeled honestly: `estimate:ESOL` is a published equation on
   exact RDKit descriptors — **not** a trained model. A trained model would report a
   `model:<version>` and a calibrated interval, and only then does the UI call it a model.

## Honesty notes

- Connecting the service does **not** turn an estimate into a learned prediction. The
  method label is driven by the service's own `model_version` prefix.
- The docking chips on the Target Network need **neither** this service nor
  `ADMET_SERVICE_URL`; they are committed, pre-computed, reproducible Vina results and ship
  with the site build.
- Never put secrets in the image or `render.yaml`; this service needs none.
