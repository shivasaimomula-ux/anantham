"""
Anantam ML service — scaffold.

Runs today with transparent heuristics so the app's prediction boundary works end to
end before any model is trained. Every response carries `model_version` and
`in_domain`; a `heuristic-*` version means "not a trained model yet". Each endpoint
marks where the trained model loads.

Contract matches src/lib/server/predict.ts.
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Anantam ML service", version="0.1.0-scaffold")


def _dock_fn(module: str, name: str):
    """Import a docking entrypoint, or raise 503 if the heavy stack isn't in this image.

    The lite deployment (Dockerfile) omits AutoDock Vina / OpenBabel / Boost, so the
    /screen/* endpoints degrade to a clear 503 rather than a 500. The live site never
    calls them — its docking evidence is pre-computed and committed."""
    import importlib

    try:
        return getattr(importlib.import_module(module), name)
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Structure-based docking needs the full image (AutoDock Vina + OpenBabel + "
                f"Boost); this deployment runs the lite image (missing: {exc.name}). Build "
                "ml-service/Dockerfile.full to enable /screen/*. The live site does not "
                "require it — its docking evidence is pre-computed (see DEPLOY.md)."
            ),
        )

# RDKit is optional at scaffold time; the heuristic degrades to logP/MW-free if absent.
try:
    from rdkit import Chem
    from rdkit.Chem import Crippen, Descriptors

    _RDKIT = True
except Exception:  # pragma: no cover
    _RDKIT = False


# ── schemas ───────────────────────────────────────────────────────────────────
class SmilesIn(BaseModel):
    smiles: str


class Prediction(BaseModel):
    value: float
    uncertainty: float | None = None
    model_version: str
    in_domain: bool


class RankIn(BaseModel):
    active_smiles: str
    route: str  # "oral" | "topical"
    candidates: list[dict]  # [{excipient_class, ratio, fed_fasted?}, ...]


class EvidenceIn(BaseModel):
    query: str
    pmids: list[str] = []


# ── module 1: ADMET ─────────────────────────────────────────────────────────────
def _logp_mw(smiles: str) -> tuple[float | None, float | None]:
    if not _RDKIT:
        return None, None
    m = Chem.MolFromSmiles(smiles)
    if m is None:
        return None, None
    return float(Crippen.MolLogP(m)), float(Descriptors.MolWt(m))


@app.post("/predict/solubility", response_model=Prediction)
def predict_solubility(inp: SmilesIn) -> Prediction:
    # TODO(module-1): load Chemprop ensemble trained on TDC Solubility_AqSolDB and
    # return mean logS + ensemble std (or conformal interval) + applicability domain.
    logp, mw = _logp_mw(inp.smiles)
    if logp is None or mw is None:
        # cannot parse — out of domain, neutral value
        return Prediction(value=-3.0, uncertainty=None, model_version="estimate:ESOL", in_domain=False)
    logS = 0.16 - 0.63 * logp - 0.0062 * mw  # reduced ESOL (Delaney)
    # `estimate:` — a published equation on exact RDKit descriptors, NOT a trained
    # model. The app keys off this prefix and keeps the label method:'heuristic'.
    return Prediction(
        value=round(logS, 2),
        uncertainty=None,  # an estimate has no calibrated interval
        model_version="estimate:ESOL",
        in_domain=(-2 <= logp <= 7 and mw <= 900),
    )


@app.post("/predict/admet")
def predict_admet(inp: SmilesIn) -> dict:
    # TODO(module-1): Chemprop multitask — Caco2_Wang, Bioavailability_Ma,
    # CYP3A4/2C9_Veith, Skin_Reaction, AMES, ClinTox — each value + uncertainty.
    sol = predict_solubility(inp)
    return {
        "solubility_logS": sol.model_dump(),
        "permeability": None,
        "bioavailability_F": None,
        "cyp3a4": None,
        "ames": None,
        "note": "scaffold — only solubility (heuristic) is wired; train the rest per README.",
    }


# ── module 2: route-specific formulation ranker ────────────────────────────────
@app.post("/formulation/rank")
def formulation_rank(inp: RankIn) -> dict:
    # TODO(module-2): oral -> LightGBM ranker on human PK fold-changes (gate: LOCO
    # Spearman >= 0.70); topical -> Potts-Guy / ML log Kp. Out of domain -> qualitative
    # priority + similarity distance, NOT a fabricated multiplier.
    return {
        "ranked": [{**c, "priority": "unscored"} for c in inp.candidates],
        "model_version": f"heuristic-{inp.route}-0",
        "in_domain": False,
        "note": "scaffold — returns candidates unscored; train the ranker per README.",
    }


# ── module 4: evidence reranker ────────────────────────────────────────────────
@app.post("/evidence/rerank")
def evidence_rerank(inp: EvidenceIn) -> dict:
    # TODO(module-4): PubTator 3 / Semantic Scholar + embedding rerank -> study type,
    # sample size, direction of effect, evidence tier.
    return {
        "query": inp.query,
        "ranked": [{"pmid": p, "tier": "unknown"} for p in inp.pmids],
        "model_version": "heuristic-evidence-0",
        "note": "scaffold — extract study type/direction per README.",
    }


# ── workflow #1: compound library construction + ADMET filtering ───────────────
class LibraryIn(BaseModel):
    actives: list[dict]  # [{name, smiles?}, ...] — smiles optional (resolved live if absent)


@app.post("/library/build")
def library_build(inp: LibraryIn) -> dict:
    """Resolve → standardise/protonate → exact physchem → ADMET label → branch.
    The root workflow (#1); its output feeds every downstream screen and phase two."""
    from pipeline.library import build_library

    return build_library(inp.actives)


# ── workflow #2: structure-based virtual screen (NEK2 prototype) ────────────────
class ScreenIn(BaseModel):
    target: str = "nek2"
    actives: list[dict]  # [{name, smiles?}, ...]
    exhaustiveness: int = 8


@app.post("/screen/dock")
def screen_dock(inp: ScreenIn) -> dict:
    """Dock the workflow-#1 candidate library into a target pocket with AutoDock Vina.
    Long-running (seconds–minutes per ligand); run async/queued in production."""
    run_screen = _dock_fn("pipeline.dock.screen", "run_screen")
    return run_screen(inp.target, inp.actives, exhaustiveness=inp.exhaustiveness)


# ── workflow #3: generic target-in → ranked-actives-out virtual screen ──────────
class TargetScreenIn(BaseModel):
    actives: list[dict]
    target: str | None = None  # registered key (e.g. "nek2")
    pdb_id: str | None = None  # or fetch from RCSB
    uniprot: str | None = None  # or AlphaFold model
    chain: str = "A"
    ligand: str | None = None  # CCD code of the pocket ligand, or "auto"
    residues: list[int] | None = None
    name: str | None = None
    exhaustiveness: int = 8


@app.post("/screen/target")
def screen_target(inp: TargetScreenIn) -> dict:
    """Dock the #1 library into ANY target (registered / PDB / UniProt→AlphaFold).
    Long-running; run async/queued in production."""
    run = _dock_fn("pipeline.dock.engine", "run")
    return run(
        inp.actives,
        target_key=inp.target,
        pdb_id=inp.pdb_id,
        uniprot=inp.uniprot,
        chain=inp.chain,
        ligand=inp.ligand,
        residues=inp.residues,
        name=inp.name,
        exhaustiveness=inp.exhaustiveness,
    )


# ── workflows #4 / #5 / #6 — share the target spec ─────────────────────────────
class TargetJob(BaseModel):
    actives: list[dict]
    target: str | None = None
    pdb_id: str | None = None
    uniprot: str | None = None
    chain: str = "A"
    ligand: str | None = None
    residues: list[int] | None = None
    name: str | None = None
    exhaustiveness: int = 8


def _target_kwargs(inp: "TargetJob") -> dict:
    return dict(target_key=inp.target, pdb_id=inp.pdb_id, uniprot=inp.uniprot, chain=inp.chain,
                ligand=inp.ligand, residues=inp.residues, name=inp.name)


@app.post("/screen/safe")
def screen_safe(inp: TargetJob) -> dict:
    """Workflow #4 — toxicity gate before docking (long-running; queue in production)."""
    run_safe_screen = _dock_fn("pipeline.dock.safescreen", "run_safe_screen")
    return run_safe_screen(inp.actives, exhaustiveness=inp.exhaustiveness, **_target_kwargs(inp))


@app.post("/screen/rescore")
def screen_rescore(inp: TargetJob) -> dict:
    """Workflow #5 — Vina dock + Vinardo rescore consensus (long-running)."""
    run_rescore = _dock_fn("pipeline.dock.rescore_screen", "run_rescore")
    return run_rescore(inp.actives, exhaustiveness=inp.exhaustiveness, **_target_kwargs(inp))


@app.post("/screen/hitfind")
def screen_hitfind(inp: TargetJob) -> dict:
    """Workflow #6 — pocket → Vina → ADMET branch into the phase-two queues (long-running)."""
    run_hitfind = _dock_fn("pipeline.dock.hitfind", "run_hitfind")
    return run_hitfind(inp.actives, exhaustiveness=inp.exhaustiveness, **_target_kwargs(inp))


@app.post("/screen/simrank")
def screen_simrank(inp: TargetJob) -> dict:
    """Workflow #8 — dock, then rerank by predicted affinity + pose stability.
    Stability is a labelled proxy unless an MD backend is configured (long-running)."""
    run_simrank = _dock_fn("pipeline.dock.simrank", "run_simrank")
    return run_simrank(inp.actives, exhaustiveness=inp.exhaustiveness, **_target_kwargs(inp))


class LeadOptIn(BaseModel):
    active: str  # known active name or SMILES
    threshold: int = 60
    max_records: int = 60
    top: int = 12


@app.post("/leadopt/delivery")
def leadopt_delivery(inp: LeadOptIn) -> dict:
    """Workflow #7 — rank real near-analogs of a known active by predicted delivery gain."""
    from pipeline.leadopt import optimize_delivery

    return optimize_delivery(inp.active, threshold=inp.threshold, max_records=inp.max_records, top=inp.top)


def _docking_available() -> bool:
    import importlib.util

    return all(importlib.util.find_spec(m) is not None for m in ("vina", "openbabel"))


@app.get("/health")
def health() -> dict:
    """Liveness + which tier this deployment is running.

    `docking=false` is the normal lite image (Dockerfile) that powers the live site's
    ADMET_SERVICE_URL path; `docking=true` is the full image (Dockerfile.full)."""
    return {
        "ok": True,
        "rdkit": _RDKIT,
        "docking": _docking_available(),
        "tier": "full" if _docking_available() else "lite",
        "version": app.version,
    }


@app.get("/")
def root() -> dict:
    return {"service": app.title, "version": app.version, "health": "/health", "docs": "/docs"}
