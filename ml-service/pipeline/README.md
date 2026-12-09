# Anantham discovery pipeline

Workflow modules built per the **Anantham Workflow Development Protocol** (Claude-assisted
build order). Critical path:

```
#1 Compound Library + ADMET  →  #2 NEK2 prototype  →  #3 Virtual Screening
      →  (#4 Safety-first, #5 Screen+rescore, #6 Hit-finding)
      →  (#7 Lead-opt, #8 Dock-simulate-rank)  →  phase-two formulation
```

## Status

| # | Workflow | State | Notes |
|---|----------|-------|-------|
| **1** | **Compound Library + ADMET filtering** | **built** | `pipeline/` — real RDKit chemistry |
| **2** | **NEK2 structure-based virtual screen** | **built** | `pipeline/dock/` — real AutoDock Vina docking |
| **3** | **Generic target-in → ranked-actives-out screen** | **built** | `pipeline/dock/engine.py` — any target, acquired live |
| **4** | **Safety-first screening** | **built** | `pipeline/dock/safescreen.py` — tox gate before docking |
| **5** | **Screen & rescore** | **built** | `pipeline/dock/rescore_screen.py` — Vina + Vinardo |
| **6** | **Hit-finding end-to-end** | **built** | `pipeline/dock/hitfind.py` — Vina + ADMET branch |
| **7** | **Lead optimisation (delivery)** | **built** | `pipeline/leadopt.py` — live analog search + ADMET |
| **8** | **Dock, simulate, rank** | **built** | `pipeline/dock/simrank.py` — MD interface + proxy |

The CNN rescorers (GNINA/DiffDock in #5) and true MD (#8) need a GPU compute host; they are
wired as interfaces and **not faked** with placeholder scores.

## Workflow #1 — what it does

`resolve → standardise + protonate → exact physchem/druglikeness → ADMET label → branch`

1. **resolve** (`resolve.py`) — a `{name, smiles?}` active → a real structure.
   `smiles` given → used as-is (`provenance: catalogue`); a bare name → PubChem PUG REST
   (`provenance: pubchem`). Unresolvable → `smiles: null` with a reason (never guessed).
   LOTUS/COCONUT/NPASS provenance is already integrated app-side (`src/lib/server/sources/lotus.ts`).
2. **standardise + protonate** (`standardize.py`) — RDKit `rdMolStandardize` (cleanup →
   largest fragment → normalise → uncharge) gives a neutral parent; **dimorphite-dl** gives
   the dominant microspecies at pH 7.4 for the docking-ready structure.
3. **descriptors** (`descriptors.py`) — **exact** MW, logP, HBD/HBA, TPSA, rotatable bonds,
   QED, Lipinski/Veber/Egan, and PAINS/Brenk structural alerts (RDKit FilterCatalog).
4. **admet** (`admet.py`) — ESOL logS and TPSA→%absorption **estimates** (clearly labelled),
   and the branch decision.

### The branch (hand-off to phase two)

- `pass` — druglike + predicted good passive absorption → straight to formulation.
- `needs_excipient` — poor predicted solubility/absorption → phase-two excipient screen.
- `excluded` — **reserved for workflow #4** (Safety-first, a predicted-tox gate); #1 never
  auto-excludes a known active on a structural alert alone.

Structural alerts (e.g. curcumin's Michael acceptor) are surfaced as **liabilities** — a
caveat on how binding evidence is read, not a disqualifier, because for known traditional
actives the alerting group is often part of the real pharmacophore.

### Honesty labels (per field)

- `computed:rdkit` — exact, from the structure.
- `estimate:ESOL`, `estimate:TPSA-%ABS` — published equations, **not** trained models and
  **not** measurements.
- Trained ADMET models (Chemprop) will report `model:<version>`; until then the label stays
  `estimate`. Nothing is fabricated.

> **Known limitation (documented, not hidden):** #1's absorption estimate is *passive* —
> it does not model first-pass metabolism. So curcumin reads `pass` here despite its famous
> poor oral bioavailability; that delivery problem is captured downstream by the human-PK
> ranker (ml-service module 2 / workflow #7), not by crude TPSA. `pass` means "no physchem
> red flag for passive absorption," not "bioavailable."

## Run it

```bash
cd ml-service
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# worked example (turmeric actives, resolved live):
python -m pipeline.library --plant turmeric --out examples/turmeric-library.json

# arbitrary actives by name:
python -m pipeline.library --names curcumin,quercetin,piperine

# or via the service:
uvicorn main:app --port 8000
# POST /library/build  {"actives":[{"name":"curcumin"}]}
```

`examples/turmeric-library.json` is a committed worked example (the "published worked case"
the protocol asks for).

## Workflow #2 — NEK2 structure-based virtual screen

Takes the #1 candidate library and docks it into a protein target's pocket with
**AutoDock Vina** (`pipeline/dock/`). This is the "swap REINVENT4 generation →
natural-product Candidate Library" node of the protocol, run end to end.

1. **target** (`dock/targets.py`) — NEK2, UniProt P51955, PDB **2W5A** (ADP-bound).
2. **prepare** (`dock/prepare.py`) — receptor chain A → protonated rigid PDBQT (OpenBabel);
   ligands → deterministic RDKit ETKDGv3 (seed 42) + MMFF → PDBQT; docking **box from the
   crystallographic ADP** (the real ATP site).
3. **dock** (`dock/vina_dock.py`) — AutoDock Vina, fixed seed, affinities in kcal/mol.
4. **screen** (`dock/screen.py`) — ranks the library + re-docks native ADP as a positive control.

### Worked result (committed: `examples/nek2/nek2-docking.json`)

| rank | compound | predicted affinity | #1 branch |
|------|----------|--------------------|-----------|
| control | ADP (native, re-docked) | −8.23 kcal/mol | — |
| 1 | demethoxycurcumin | **−8.90** | pass |
| 2 | bisdemethoxycurcumin | −8.65 | pass |
| 3 | curcumin | −8.51 | pass |
| 4 | ar-turmerone | −7.31 | pass |
| 5 | turmerone | −7.11 | pass |

The native ligand re-docks strongly (−8.23), validating the box/receptor; all three
curcuminoids out-score it — predicted competitive ATP-pocket binders of NEK2.

> **Honesty:** scores are **predicted** docking affinities (`docking:AutoDock-Vina`),
> **not** measured Kd/IC50. Binding free energy (MM-GB/PBSA) is a further step — not
> computed here and not faked. Results are reproducible (fixed seeds).

## Workflow #3 — generic target-in → ranked-actives-out screen

Generalises #2 so the pipeline runs against **any** target, acquired on demand
(`pipeline/dock/engine.py`):

1. **acquire** (`dock/acquire.py`) — PDB id → RCSB, or UniProt → AlphaFold model
   (apo). Finds the bound ligand and resolves its SMILES (for the control) from the
   RCSB chemical-component dictionary.
2. **pocket** (`dock/pocket.py`) — three honest strategies: a **co-crystal ligand**
   box (holo), an **active-site-residue** box (apo / AlphaFold), or **fpocket** (only
   if installed). No guessed box — it errors if none applies.
3. **engine** (`dock/engine.py`) — acquire → prep → pocket → #1 library → dock → rank,
   with the native ligand re-docked as a control. `POST /screen/target` + CLI.

### Worked result (committed: `examples/cox2/cox2-docking.json`)

Human **COX-2 (PTGS2)**, structure **5KIR fetched live from RCSB**, pocket from the
co-crystal **rofecoxib (RCX)**, turmeric library docked:

| rank | compound | predicted affinity |
|------|----------|--------------------|
| control | rofecoxib (native, re-docked) | **−10.08 kcal/mol** |
| 1 | bisdemethoxycurcumin | −8.88 |
| 2 | curcumin | −8.60 |
| 3 | demethoxycurcumin | −8.54 |
| 4 | ar-turmerone | −8.01 |
| 5 | turmerone | −7.97 |

The potent COX-2 drug rofecoxib re-docks strongest (−10.08), validating the pocket;
curcuminoids score as real but weaker binders — consistent with curcumin's known,
modest COX-2 inhibition. A new target, docked by the same engine, acquired automatically.

> Auto ligand-detection (`--ligand auto`) is a convenience and can be fooled by a
> cofactor/glycan larger than the real ligand (e.g. heme/NAG in COX-2) — pass the ligand
> CCD explicitly for rigour, as this example does (`--ligand RCX`).

## Workflows #4 / #5 / #6 (built on the #3 engine)

**#4 Safety-first** (`dock/safescreen.py`) — a transparent genotoxic/reactive structural-alert
gate (`pipeline/safety.py`) runs BEFORE docking; unsafe actives are dropped and logged with
the reason, only survivors are docked. Worked example (`examples/nek2/nek2-safescreen.json`):
the turmeric library spiked with **aristolochic acid** (a real carcinogen) — the gate
**excludes it on its aromatic-nitro alert**, docks the 5 curcuminoids/sesquiterpenes.

**#5 Screen & rescore** (`dock/rescore_screen.py`) — docks with Vina, then rescores each top
pose with the **Vinardo** scoring function; every hit carries two predicted scores and a
consensus rank (the fix for "unlabelled scores"). Worked example
(`examples/nek2/nek2-rescore.json`). GNINA/DiffDock CNN rescoring needs a GPU — the upgrade,
flagged not faked.

**#6 Hit-finding end to end** (`dock/hitfind.py`) — pocket → Vina → the #1 ADMET gate, routing
each docked hit into phase two: good absorption → formulation-ready; poor absorption →
excipient queue. Worked example (`examples/nek2/nek2-hitfind.json`): curcumin, quercetin,
**rutin** vs NEK2 — rutin docks strongest (−8.98) but is routed to **needs-excipient**
(%abs ~16), the exact delivery case Anantham targets; curcumin/quercetin are formulation-ready.

## Workflow #7 — Lead optimisation for delivery

`pipeline/leadopt.py` — for a known active, find REAL near-analogs (live ChEMBL + PubChem
2-D similarity, merged/deduped) and rank them by predicted **delivery gain** (Δ absorption +
Δ solubility from the #1 estimates), keeping Morgan r=2/2048 Tanimoto so they stay close
tweaks. No de-novo generation (REINVENT4 omitted).

Worked example (`examples/leadopt/curcumin-delivery.json`): 50 curcumin analogs ranked;
top hit **dehydrozingerone** (a real simplified-curcumin analog), Δ%abs +16, ΔlogS +1.6,
Tanimoto 0.74 — followed by ferulate derivatives.

> Honesty: analogs are real compounds (`source: pubchem/chembl`); delivery is the #1
> estimate; **activity retention is inferred from similarity, not measured**; MM-GB/PBSA
> and learned physchem (KERMT/MegaMolBART) are the upgrade.

## Workflow #8 — Dock, simulate, rank

`pipeline/dock/simrank.py` — docks the #1 library, then reranks by predicted affinity +
pose stability. `pipeline/dock/simulate.py` defines the **MD backend interface**
(`md_available` / `run_md` / `excipient_interaction`, the reusable phase-two API–excipient
leg) and a transparent **stability proxy** (pose dominance + rigidity) used when no backend
is configured. Worked example: `examples/nek2/nek2-simrank.json`.

> Honesty: true MD (GROMACS/OpenMM, GPU) is **not** run here — `run_md` raises rather than
> fabricate a trajectory. The proxy is always labelled `md: false`, `method: "proxy:..."`,
> and is an indicator from docking output, never a simulated stability.

## System dependencies (for #2)

`vina` builds from source and needs Boost + SWIG + a C++ compiler. OpenBabel ships as a
wheel. On Debian/Ubuntu:

```bash
apt-get install -y libboost-all-dev swig g++
pip install -r requirements.txt
```

Docking is CPU-bound and slow per ligand; in production run `/screen/dock` as a queued
job, not a synchronous request. GNINA/DiffDock rescoring (#5) and MD (#8) need GPU and
will be a separate compute service — never placeholder scores.

## Wiring the docking evidence into the web app

Docking is minutes-per-ligand — it is **not** a live per-request call, and the app has no
database to queue results in. So the real, committed Vina worked-examples are exported into
a small reference index the SvelteKit app reads directly:

```bash
python -m pipeline.export_evidence   # writes ../src/lib/data/docking-evidence.json
```

`export_evidence.py` distils every `examples/**/*-docking.json` into one record per target,
keyed by **UniProt accession**, carrying the native-control affinity, the best botanical,
per-ligand affinities, the engine/pocket provenance, a `controlOutranked` flag, and an
honest per-target `caveat` (e.g. CA2 is a Zn metalloenzyme Vina mis-scores). The app's
`/api/plant/[slug]/targets` endpoint overlays this onto any live target whose accession
matches (`src/lib/data/docking.ts` → `dockingForAccession`), and the Explore **Target
Network** shows a `⬡ Vina −X.X kcal/mol · computed` chip — always labelled **predicted,
pre-computed, not measured, not live**. Re-run the exporter whenever a new target is docked.

The current index docks each plant's actives into the targets its own LIVE graph
surfaces, so the chips appear on the real pages:

| Plant(s) | Target (UniProt) | Native control re-dock | Note |
|---|---|---|---|
| turmeric, white turmeric | MAOB P27338 | safinamide −9.51 | |
| turmeric, white turmeric | AKR1B1 P15121 | IDD594 −9.66 | |
| turmeric, white turmeric | CA2 P00918 | acetazolamide −6.57 | ⚠ Zn metalloenzyme |
| ginger | CYP1A2 P05177 | α-naphthoflavone −13.04 | ⚠ heme enzyme |
| artemisia | CYP2B6 P20813 | 4-Cl-phenylimidazole −6.35 | ⚠ heme enzyme |
| holy basil | RORC P51449 | inverse agonist −10.96 | rosmarinic acid −9.51 |
| (prototypes) | NEK2 P51955, COX-2 P35354 | ADP −8.23, rofecoxib −10.08 | |

Ashwagandha (live graph resolves only to the NF-κB complex — no reversible docking
pocket; withaferin A acts covalently) and Picrorhiza (no measured ChEMBL targets for
its iridoid glycosides) honestly get no chip. Targets whose pocket is defined by a
small co-crystal ligand that a large botanical cannot fit (e.g. curcuminoids vs the
MAO-A harmine cage) are dropped by the exporter rather than shown empty.

## ADMET prediction boundary (`ADMET_SERVICE_URL`)

The app's `src/lib/server/predict.ts` calls `/predict/solubility` when `ADMET_SERVICE_URL`
is set. The service labels its own method in `model_version`: a `model:…` version is a
trained model (surfaced as `method:'model'` with an interval); an `estimate:…`/`heuristic`
version stays `method:'heuristic'` — the service being connected never upgrades an estimate
into a learned prediction. This service runs on a compute host (Render/Modal/HF Spaces),
**not** Vercel, because of the Boost/Vina/RDKit stack.
