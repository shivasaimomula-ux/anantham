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
| **1** | **Compound Library + ADMET filtering** | **built** | this package — runs here, real RDKit chemistry |
| 2 | NEK2 prototype (swap generation → NP library) | pending | needs docking (AutoDock Vina) |
| 3 | Small-molecule virtual screening | pending | docking engine; GPU-friendly |
| 4 | Safety-first screening | pending | predicted-tox gate ahead of docking |
| 5 | Screen & rescore | pending | Vina + GNINA/DiffDock consensus |
| 6 | Hit-finding end-to-end | pending | fpocket → Vina → ADMET |
| 7 | Lead optimisation (delivery) | partial | consumes the ml-service PK ranker |
| 8 | Dock, simulate, rank | pending | short MD (GROMACS / ALCHEMI) |

Docking/MD workflows (#2, #3, #5, #6, #8) need heavy binaries and GPU; they will be
built as a compute service, **not faked** with placeholder scores.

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
