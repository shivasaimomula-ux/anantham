# HERBENZO / Anantam — Project Phases & Deployment Guide

*Owner: HERBENZO Ayurvedic and Herbal Private Limited · Last updated: 2026-12-07*

This document answers three questions:

1. **What are the phases of the project?** (one clear roadmap)
2. **How do we deploy?** (the exact flow + settings)
3. **Which phases are in the deployment running right now?**

> ⚠️ **A note on the word "Phase."** Older files use *Phase 1 / Phase 2* in **two different
> senses**, which is confusing. This document replaces both with one numbered roadmap (Phase 0–8
> below). For reference, the legacy meanings were:
> - **Product sense** (`README.md`, homepage): *Phase 1 = discovery engine*, *Phase 2 = formulation engine*.
> - **Infrastructure sense** (`docs/architecture-v2.md`, `docs/phase1-memory.md`): *Phase 1 = the Postgres "memory" layer*.
>
> In the unified roadmap: product Phase 1 → **Phase 1**, product Phase 2 → **Phase 2**, and the
> infrastructure "memory layer" → **Phase 5**.

---

## Part 1 — The project phases (unified roadmap)

Status key: ✅ built & deployed · 🔜 next · ◻ planned

| # | Phase | What it is | Status |
|---|-------|-----------|--------|
| **0** | **Scientific foundations & accuracy** | Natural-product filtering, solubility/BCS logic, honest formulation display, **no-cache-on-failure**, provenance source-class tagging. The correctness bedrock. | ✅ |
| **1** | **Live discovery engine** | The core pipeline: **Source → Compounds → Targets → Disease**, computed live by fanning out across open scientific data. *(legacy "product Phase 1")* | ✅ |
| **2** | **Formulation engine** | Designs a formulation around the **claim-carrying marker** compound + route-aware functional excipients. *(legacy "product Phase 2")* | ✅ |
| **3** | **Honesty / clean-room & provenance** | Demo vs. **sandbox (clean-room) mode**, request-scoped context, every value labelled *measured / hypothesis / catalogue / heuristic*. | ✅ |
| **4** | **Company & research positioning** | The reviewer-facing site: **Research, Technology, Company, Careers** pages; DPIIT/AI-NLP framing; dataset-scale metrics; abstracted data-source names. | ✅ |
| **5** | **Durable memory & scale** | The optional **Postgres "memory" layer** (`DATABASE_URL` + admin ingest) so reads are instant and immune to upstream outages; scale the species universe. *(legacy "infrastructure Phase 1")* | ◻ |
| **6** | **Learned AI/ML models** | Trained **ADMET/PK models** (via `ml-service/` + `ADMET_SERVICE_URL`), **target-discovery** foundation models (Gemma/C2S-class, TxGemma), NPClassifier marker detection, learned formulation optimisation. | ◻ |
| **7** | **Wet-lab validation** | In-vitro assays confirming predicted mechanisms → in-vivo / clinical for product claims. Moves products up the TRL ladder. | 🔜 |
| **8** | **Regulatory & commercialisation** | FSSAI / AYUSH-proprietary / cosmetic dossiers; production & manufacturing of finished products. | ◻ |

### Two other "phase" lenses that also matter

**A. The per-query pipeline** (what the engine runs every time, live):

```
I. Source  →  II. Compounds  →  III. Targets  →  IV. Disease  →  V. Formulation
(plant-       (bioactives,       (proteins +       (target–disease   (marker +
 derived       drug-likeness)     binding)          associations)     excipients)
 today)
```

**B. The scientific validation ladder** (maturity / TRL):

| Tier | State | Meaning |
|------|-------|---------|
| In-silico | ✅ Live (TRL 4–5) | The platform computes and produces dossiers today. |
| In-vitro | 🔜 Next (Phase 7) | First wet-lab confirmation of predicted mechanisms. |
| In-vivo / clinical | ◻ Planned | Pharmacology and, for product claims, human studies. |

---

## Part 2 — How to deploy

### Architecture in one line
**SvelteKit** app (config lives in `vite.config.ts`, using **`@sveltejs/adapter-auto`**, which
auto-detects Vercel). API routes fan out **live** to open scientific data sources; responses are held
in an **in-memory cache (6 h)**; heavy endpoints are given up to **60 s** (`export const config = { maxDuration: 60 }`).

### The deploy flow (how it actually happens)

**You do not deploy by hand. GitHub → Vercel deploys automatically.**

```
git push origin main   →   Vercel detects the push   →   builds   →   live on the Vercel URL
```

Every commit to `main` triggers a new Vercel deployment. There is no manual "deploy" button to press.

### First-time setup (only once)
1. In Vercel, **Add New → Project → Import** the GitHub repo `shivasaimomula-ux/anantham`.
2. Framework preset: **SvelteKit** (auto-detected). Build command and output are automatic.
3. Add environment variables (see table below) under **Settings → Environment Variables**.
4. **Deploy.**

### Environment variables

| Variable | Needed? | What it does |
|----------|---------|--------------|
| `NCBI_API_KEY` | **Recommended** | Lifts the PubMed rate limit. Free from ncbi.nlm.nih.gov (Settings → API Key). Without it, PubMed calls degrade on a shared IP. |
| `DATABASE_URL` | Optional (Phase 5) | Turns on the Postgres memory layer. **Unset → the app falls back to the live fan-out and works exactly as now.** Use a pooled connection string on serverless (Neon/Supabase/Vercel Postgres). |
| `ADMIN_TOKEN` | Optional | Guards `POST /api/admin/ingest` (materialising species into the store). Only needed with `DATABASE_URL`. |
| `ADMET_SERVICE_URL` | Optional (Phase 6) | Points at the trained ML service (`ml-service/`). Set → ADMET/physchem come from trained models; unset → labelled heuristics. |

### Confirming a deployment
`vercel.com → anantham project → Deployments`. The top row should be the latest commit on `main`,
status **Ready**. Click **Visit** to open the live `…vercel.app` URL. On error, open the row's **Build
Logs**, or **Redeploy** a known-good earlier deployment.

### Pointing the custom domain (`herbenzo.com`)
```
Project → Settings → Domains → Add  →  herbenzo.com  and  www.herbenzo.com
```
Vercel shows the DNS records to create (an **A record** for the apex + a **CNAME** for `www`). Set
those at your domain's DNS provider. Vercel issues SSL automatically once DNS propagates.

> ⚠️ **Back up the current Wix site first** — once DNS points to Vercel, the old `herbenzo.com`
> site goes offline. (This is intended: "Anantam becomes herbenzo.com.")

### Rollback
If a deploy breaks the site: Deployments → pick the last **Ready** one → **⋯ → Promote to Production**
(or **Redeploy**). Your previous versions are always one click away.

---

## Part 3 — What's in the deployment running RIGHT NOW

**Hosting:** the Vercel project, auto-deployed from `main` (latest revamp commit). Currently served on
the **`…vercel.app` project URL** — **not yet on `herbenzo.com`** (domain repoint pending).

**Phases live in this deployment:** **0, 1, 2, 3, 4.**
- ✅ Scientific foundations & accuracy (Phase 0)
- ✅ Live discovery engine — Source → Compounds → Targets → Disease (Phase 1)
- ✅ Formulation engine (Phase 2)
- ✅ Honesty / clean-room & provenance (Phase 3)
- ✅ Company & research positioning — the full reviewer-facing site (Phase 4)

**Pages live:** Overview · Research · Technology · Company · Careers · Explore · Discover · Design ·
Formulate · Formula · How It Works (+ the `/api/*` endpoints that power them).

**Configuration in effect:** `adapter-auto` (Vercel), API `maxDuration` 60 s, 6 h in-memory cache,
**live fan-out** to open scientific data.

**NOT in this deployment yet:**
- ◻ **Durable memory** (Phase 5) — `DATABASE_URL` is unset, so every request uses the live fan-out
  (correct and honest, but slower cold and dependent on upstream uptime).
- ◻ **Learned ML models** (Phase 6) — `ADMET_SERVICE_URL` unset → ADMET/physchem use labelled
  heuristics, not trained models.
- 🔜 **Wet-lab validation** (Phase 7) and ◻ regulatory/commercialisation (Phase 8).
- **Custom domain** not yet pointed (on the `…vercel.app` URL).
- **Founding-team bios** — still a placeholder on Company & Careers.

**To verify what your deployment has set:** check `Settings → Environment Variables` in Vercel —
confirm `NCBI_API_KEY` is present (recommended); the other three being empty is the expected,
working state for the current deployment.

---

## Quick status snapshot

| Area | State |
|------|-------|
| Platform (in-silico discovery + formulation) | ✅ Live |
| Honesty / clean-room provenance | ✅ Live |
| Reviewer-facing company site (for AI credits & grants) | ✅ Live on Vercel URL |
| Custom domain `herbenzo.com` | ◻ Needs DNS repoint |
| Durable DB + learned ML models | ◻ Phases 5–6, not enabled |
| Wet-lab validation | 🔜 Phase 7 |
| Team bios on site | ◻ Pending real content |
