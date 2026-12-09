"""
Safety assessment — the predicted-toxicity gate of workflow #4.

A curated catalogue of well-established structural alerts (Benigni–Bossa / Brenk style),
each with a concern level:

  * `exclude` — genotoxic / strongly reactive classes (aromatic nitro, N-nitroso, azo,
    azide, epoxide, aziridine, hydrazine, …). A match drops the active BEFORE expensive
    docking and logs the reason — never hidden (protocol #4).
  * `flag`    — lower-concern reactivity / interference (Michael acceptor, aldehyde,
    alkyl halide, aromatic amine, …). Surfaced as a caveat, not an exclusion — for a known
    traditional active the group is often part of the pharmacophore (e.g. curcumin).

This is a transparent SMARTS gate, labelled `method: structural-alerts`. Trained toxicity
models (AMES / hERG / DILI via TDC) are the upgrade and would report `model:<version>`;
until then nothing is presented as a measured tox endpoint.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from rdkit import Chem

# (name, SMARTS, concern). Kept small and defensible rather than exhaustive.
_ALERTS: list[tuple[str, str, str]] = [
    ("aromatic_nitro", "[c][N+](=O)[O-]", "exclude"),
    ("aliphatic_nitro", "[CX4][N+](=O)[O-]", "exclude"),
    ("n_nitroso", "[NX3][NX2]=O", "exclude"),
    ("nitroso", "[#6][NX2]=O", "exclude"),
    ("azo", "[#6]N=N[#6]", "exclude"),
    ("azide", "[NX2]=[NX2+]=[NX1-]", "exclude"),
    ("epoxide", "[OX2r3]1[#6r3][#6r3]1", "exclude"),
    ("aziridine", "[NX3r3]1[#6r3][#6r3]1", "exclude"),
    ("hydrazine", "[NX3][NX3]", "exclude"),
    ("diazo", "[#6]=[NX2+]=[NX1-]", "exclude"),
    ("isocyanate_isothiocyanate", "[NX2]=[CX2]=[OX1,SX1]", "exclude"),
    ("michael_acceptor", "[CX3]=[CX3][CX3]=[OX1]", "flag"),
    ("aldehyde", "[CX3H1](=O)[#6]", "flag"),
    ("alkyl_halide", "[CX4][Cl,Br,I]", "flag"),
    ("aromatic_amine", "[c][NX3;H2,H1;!$(NC=O)]", "flag"),
    ("thiol", "[#6][SX2H]", "flag"),
    ("perhalo_methyl", "[CX4]([F,Cl,Br,I])([F,Cl,Br,I])[F,Cl,Br,I]", "flag"),
]

_COMPILED = [(name, Chem.MolFromSmarts(sm), concern) for name, sm, concern in _ALERTS]

SAFE = "safe"
FLAG = "flag"
EXCLUDE = "exclude"


@dataclass
class Safety:
    decision: str  # safe | flag | exclude
    exclude_alerts: list[str] = field(default_factory=list)
    flag_alerts: list[str] = field(default_factory=list)
    method: str = "structural-alerts (Benigni–Bossa/Brenk style)"
    reason: str = ""


def assess(smiles: str) -> Safety:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return Safety(decision=EXCLUDE, reason="unparseable structure")
    excl, flg = [], []
    for name, patt, concern in _COMPILED:
        if patt is not None and mol.HasSubstructMatch(patt):
            (excl if concern == "exclude" else flg).append(name)
    if excl:
        return Safety(decision=EXCLUDE, exclude_alerts=sorted(set(excl)), flag_alerts=sorted(set(flg)),
                      reason="genotoxic/reactive alert(s): " + ", ".join(sorted(set(excl))))
    if flg:
        return Safety(decision=FLAG, flag_alerts=sorted(set(flg)),
                      reason="reactivity caveat(s): " + ", ".join(sorted(set(flg))))
    return Safety(decision=SAFE, reason="no structural alert")
