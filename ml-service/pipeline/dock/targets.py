"""
Target registry — the "Target Mapping → Structure Acquisition" nodes of workflow #2.

Each target names its UniProt accession, a PDB structure, the chain to use as the
rigid receptor, and the HETATM residue whose coordinates define the docking box
(a co-crystallised ligand marking the real pocket). Starting from an ADP/ATP-bound
structure means the box is the genuine ATP-competitive site, not a guess.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

_HERE = os.path.dirname(__file__)
_STRUCT_DIR = os.path.normpath(os.path.join(_HERE, "..", "..", "examples"))


@dataclass
class Target:
    key: str
    name: str
    uniprot: str
    pdb_id: str
    chain: str
    box_ligand: str  # HETATM resname whose centroid/extent defines the box
    pdb_path: str  # committed structure file
    note: str = ""


TARGETS: dict[str, Target] = {
    "nek2": Target(
        key="nek2",
        name="NEK2 (NIMA-related kinase 2)",
        uniprot="P51955",
        pdb_id="2W5A",
        chain="A",
        box_ligand="ADP",  # ADP-bound ATP pocket → ATP-competitive site
        pdb_path=os.path.join(_STRUCT_DIR, "nek2", "2W5A.pdb"),
        note="Human NEK2 kinase, ADP-bound (ATP pocket). Box = crystallographic ADP.",
    ),
}


def get_target(key: str) -> Target | None:
    return TARGETS.get(key.lower())
