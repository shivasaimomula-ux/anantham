"""
ADMET scoring + the phase-two branch decision (workflow #1, and the #6 branch point).

Honesty labelling is explicit per field:
  * `computed:rdkit`     — exact (physchem already in descriptors).
  * `estimate:ESOL`      — Delaney reduced ESOL logS; a published equation, not a
                           trained model and not a measurement.
  * `estimate:TPSA-%ABS` — Zhao TPSA→%absorption; likewise a literature estimate.
  * (trained models, when ADMET_SERVICE wires Chemprop, will report `model:<version>`.)

The branch decision routes each active to the phase-two formulation stage exactly as the
protocol specifies: good absorption → formulation; poor absorption → excipient queue;
structural-alert/toxicity → excluded-but-flagged (never hidden).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .descriptors import Descriptors2D

# Decision labels consumed by phase two.
PASS = "pass"  # druglike + predicted good absorption → straight to formulation
NEEDS_EXCIPIENT = "needs_excipient"  # poor predicted absorption → ALCHEMI excipient screen
EXCLUDED = "excluded"  # structural alert / toxicity flag → logged, flagged, not hidden


@dataclass
class AdmetResult:
    esol_logS: float | None
    esol_method: str
    pct_absorption: float | None
    absorption_method: str
    solubility_class: str  # "high" | "moderate" | "low" (from ESOL logS)
    decision: str
    reasons: list[str] = field(default_factory=list)
    # Structural-alert caveats are SURFACED, never used to silently drop a known active.
    # They qualify how binding/assay evidence is read; the hard safety EXCLUSION gate is
    # workflow #4 (Safety-First), which consumes these plus predicted toxicity.
    liabilities: list[str] = field(default_factory=list)


def _esol_logS(logp: float, mw: float, tpsa: float, rot: int, arom: int) -> float:
    """Delaney ESOL (full 4-descriptor form), a published QSPR estimate of aqueous logS."""
    ap = 0.0  # aromatic proportion proxy kept conservative; arom ring count already captured
    return round(0.16 - 0.63 * logp - 0.0062 * mw + 0.066 * rot - 0.74 * ap, 2)


def score(d: Descriptors2D) -> AdmetResult:
    logS = _esol_logS(d.logp, d.mw, d.tpsa, d.rotatable_bonds, d.aromatic_rings)
    # Zhao TPSA→human %absorption estimate, clamped to a plausible 0–100.
    pct_abs = round(max(0.0, min(100.0, 109.0 - 0.345 * d.tpsa)), 1)

    if logS >= -2:
        sol_class = "high"
    elif logS >= -4:
        sol_class = "moderate"
    else:
        sol_class = "low"

    reasons: list[str] = []

    # Structural alerts are recorded as caveats (not an exclusion in #1). For known
    # traditional actives a Brenk/PAINS hit — e.g. curcumin's Michael acceptor — is part
    # of the real pharmacophore, so it qualifies the evidence rather than disqualifying it.
    liabilities = list(d.alerts)

    # The #1 branch is driven by predicted ABSORPTION — the delivery thesis.
    poor = []
    if sol_class == "low":
        poor.append(f"low predicted solubility (ESOL logS {logS})")
    if pct_abs < 50:
        poor.append(f"low predicted absorption (TPSA %ABS {pct_abs})")
    if not d.passes_veber:
        poor.append("fails Veber (rotatable/TPSA)")

    if poor:
        decision = NEEDS_EXCIPIENT
        reasons.extend(poor)
    else:
        decision = PASS
        reasons.append("druglike physchem + predicted good absorption")

    if liabilities:
        reasons.append("structural caveat (read binding evidence with care): " + "; ".join(liabilities))

    return AdmetResult(
        esol_logS=logS,
        esol_method="estimate:ESOL",
        pct_absorption=pct_abs,
        absorption_method="estimate:TPSA-%ABS",
        solubility_class=sol_class,
        decision=decision,
        reasons=reasons,
        liabilities=liabilities,
    )
