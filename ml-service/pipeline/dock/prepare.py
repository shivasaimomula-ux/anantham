"""
Receptor + ligand preparation and pocket box — workflow #2 "Preparation / Pocket".

Receptor: extract the chosen protein chain from the crystal structure, protonate at
pH 7.4, convert to a rigid PDBQT (OpenBabel). Ligand: deterministic RDKit ETKDG 3D
embedding (fixed seed) + MMFF, converted to a flexible PDBQT. Box: centroid and
extent of the co-crystallised reference ligand + padding.

Everything is reproducible (fixed seed) and uses public, standard cheminformatics.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from rdkit import Chem
from rdkit.Chem import AllChem

# OpenBabel is noisy on protein perception; keep the stderr chatter down.
from openbabel import pybel  # type: ignore
from openbabel import openbabel as _ob  # type: ignore

_ob.obErrorLog.SetOutputLevel(0)

PH = 7.4
SEED = 42
MIN_BOX = 18.0  # Å — floor on each box dimension so small refs never clip the pocket


@dataclass
class Box:
    center: list[float]
    size: list[float]
    ref_atoms: int


def _fixed(line: str, a: int, b: int) -> float:
    return float(line[a:b])


def box_from_ligand(pdb_path: str, resname: str, pad: float = 8.0) -> Box:
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    with open(pdb_path) as fh:
        for ln in fh:
            if ln.startswith("HETATM") and ln[17:20].strip() == resname:
                xs.append(_fixed(ln, 30, 38))
                ys.append(_fixed(ln, 38, 46))
                zs.append(_fixed(ln, 46, 54))
    if not xs:
        raise ValueError(f"no HETATM {resname} in {pdb_path}")
    center = [sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs)]
    size = [
        max(max(xs) - min(xs) + pad, MIN_BOX),
        max(max(ys) - min(ys) + pad, MIN_BOX),
        max(max(zs) - min(zs) + pad, MIN_BOX),
    ]
    return Box(center=[round(c, 2) for c in center], size=[round(s, 2) for s in size], ref_atoms=len(xs))


def prepare_receptor(pdb_path: str, chain: str, out_pdbqt: str) -> str:
    """Protein chain → protonated rigid receptor PDBQT."""
    chain_pdb = out_pdbqt.replace(".pdbqt", "_chain.pdb")
    with open(pdb_path) as fh, open(chain_pdb, "w") as out:
        for ln in fh:
            if ln.startswith("ATOM") and len(ln) > 21 and ln[21] == chain:
                out.write(ln)
            elif ln.startswith("TER") and len(ln) > 21 and ln[21] == chain:
                out.write(ln)
        out.write("END\n")
    m = next(pybel.readfile("pdb", chain_pdb))
    m.OBMol.CorrectForPH(PH)
    m.addh()
    m.write("pdbqt", out_pdbqt, opt={"r": True}, overwrite=True)
    return out_pdbqt


def prepare_ligand(smiles: str, out_pdbqt: str) -> bool:
    """SMILES → deterministic 3D (RDKit ETKDG, fixed seed) + MMFF → flexible PDBQT."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return False
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = SEED
    if AllChem.EmbedMolecule(mol, params) != 0:
        p2 = AllChem.ETKDGv3()
        p2.randomSeed = SEED
        p2.useRandomCoords = True
        if AllChem.EmbedMolecule(mol, p2) != 0:
            return False
    try:
        AllChem.MMFFOptimizeMolecule(mol)
    except Exception:
        pass
    obm = pybel.readstring("mol", Chem.MolToMolBlock(mol))
    obm.write("pdbqt", out_pdbqt, overwrite=True)
    return True
