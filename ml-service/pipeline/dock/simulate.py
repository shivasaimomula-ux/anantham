"""
Workflow #8 — pose stability: MD interface + a transparent proxy.

The protocol's #8 is dock → short MD (GROMACS) → trajectory analysis → stability rerank,
and the MD leg is reused in phase two for API–excipient interaction modelling.

Real MD (GROMACS/OpenMM, ideally GPU, with ligand parametrisation) is a compute-service
step — it is NOT run in this environment. So this module:

  * defines the MD BACKEND INTERFACE (`md_available`, `run_md`, `excipient_interaction`)
    that a real backend plugs into; and
  * provides a transparent STABILITY PROXY computed from the docking output, used only
    when no MD backend is configured.

Honesty: the proxy is always labelled `md: false`, `method: "proxy:..."`. It is an
indicator derived from pose energetics + flexibility — NOT a simulated stability, and it
is never presented as an MD result. True MD returns `md: true` with a `model`/engine tag.
"""
from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field


def md_available() -> str | None:
    """Return the configured MD backend name, or None. A real deploy sets MD_BACKEND and
    installs the engine (GROMACS `gmx` / OpenMM); here that is intentionally absent."""
    backend = os.environ.get("MD_BACKEND")
    if backend:
        return backend
    if shutil.which("gmx") or shutil.which("gmx_mpi"):
        return "gromacs"
    return None


@dataclass
class Stability:
    index: float  # 0..1, higher = more stable predicted pose
    md: bool
    method: str
    components: dict = field(default_factory=dict)
    note: str = ""


def stability_proxy(vina_modes: list[float], rotatable_bonds: int) -> Stability:
    """Transparent proxy from docking output — NOT molecular dynamics.
    - dominance: energy gap between the best pose and the 2nd (a clear winner is more defined).
    - rigidity: fewer rotatable bonds → less conformational wobble.
    """
    if not vina_modes:
        return Stability(index=0.0, md=False, method="proxy:none", note="no poses")
    gap = (vina_modes[1] - vina_modes[0]) if len(vina_modes) > 1 else 1.0
    dominance = max(0.0, min(gap / 2.0, 1.0))  # 2 kcal/mol gap → full
    rigidity = 1.0 / (1.0 + rotatable_bonds / 5.0)
    index = round(0.5 * dominance + 0.5 * rigidity, 3)
    return Stability(
        index=index,
        md=False,
        method="proxy:dominance+rigidity",
        components={"pose_dominance": round(dominance, 3), "rigidity": round(rigidity, 3),
                    "best_pose_gap_kcal": round(gap, 2), "rotatable_bonds": rotatable_bonds},
        note="heuristic proxy from docking output — NOT a molecular-dynamics result",
    )


def run_md(receptor_pdbqt: str, pose_pdbqt: str, ns: float = 5.0) -> Stability:
    """MD backend interface. Raises until a real backend (GROMACS/OpenMM) is wired —
    we never return fabricated trajectory stability."""
    backend = md_available()
    if backend is None:
        raise NotImplementedError(
            "no MD backend configured (set MD_BACKEND + install GROMACS/OpenMM on a compute host). "
            "Use stability_proxy() for a transparent docking-derived indicator instead."
        )
    # TODO(md-backend): parametrise ligand (GAFF/OpenFF), solvate, minimise, equilibrate,
    # run `ns` of production MD, compute ligand-RMSD stability + interaction energy, and
    # return Stability(md=True, method=f"md:{backend}", ...). Not implemented here.
    raise NotImplementedError(f"MD backend '{backend}' present but adapter not implemented in this build")


def excipient_interaction(api_smiles: str, excipient_smiles: str) -> Stability:
    """Phase-two hook: API–excipient interaction stability (the reusable MD leg).
    Requires a real MD backend; it does not fabricate an interaction strength."""
    raise NotImplementedError(
        "API–excipient interaction modelling needs the MD backend (GROMACS/OpenMM, "
        "ALCHEMI/cuPotential where GPU is available) — the phase-two compute step."
    )
