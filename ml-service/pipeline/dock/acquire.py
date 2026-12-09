"""
Structure acquisition — the "Structure Acquisition (RCSB / AlphaFold)" node of #3.

Given a target spec, fetch a 3D structure: a PDB id from RCSB, or a UniProt accession
from the AlphaFold model DB (an apo model — no bound ligand, so the pocket is found via
residues/fpocket downstream). Also finds the bound ligand in a holo structure and
resolves its SMILES (for the positive-control re-dock), from the RCSB chemical component
dictionary. Downloads are public data files, never executables.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import requests

_CA = "/root/.ccr/ca-bundle.crt"
_VERIFY = _CA if os.path.exists(_CA) else True
_UA = {"User-Agent": "Anantham/1.0 (open medicinal-plant informatics)"}

_RCSB_PDB = "https://files.rcsb.org/download/{pdb}.pdb"
_ALPHAFOLD = "https://alphafold.ebi.ac.uk/files/AF-{acc}-F1-model_v4.pdb"
_CHEMCOMP = "https://data.rcsb.org/rest/v1/core/chemcomp/{ccd}"

# HETATM residues that are solvent / ions / cryo-additives / cofactors / glycans —
# never the small-molecule ligand of interest. (Auto-detect is a convenience; for rigour
# pass the ligand CCD explicitly, since a cofactor/glycan can outsize the real ligand.)
_NON_LIGAND = {
    # solvent, ions, buffers, cryo-additives
    "HOH", "DOD", "NA", "CL", "MG", "MN", "ZN", "CA", "K", "FE", "FE2", "CU", "NI",
    "CO", "CD", "HG", "BR", "IOD", "SO4", "PO4", "PI", "GOL", "EDO", "PEG", "PG4",
    "ACT", "DMS", "TRS", "BME", "IMD", "FMT", "NO3", "ACY", "MES", "EPE", "FLC",
    "NH4", "CAC", "MLI", "TLA", "CIT", "BCT",
    # heme / porphyrin cofactors
    "HEM", "HEC", "HEA", "HEB", "COH", "HAS", "DHE", "SRM", "VER",
    # flavin / nicotinamide / other redox cofactors (outsize the real inhibitor and
    # sit in the catalytic—not the druggable—site; pass --ligand explicitly to dock
    # one of these on purpose, e.g. ADP in a kinase, which is deliberately NOT listed)
    "FAD", "FDA", "FMN", "FMA", "NAP", "NDP", "NAD", "NAI", "NAH", "NAX", "SAM", "SAH", "PLP", "TPP", "BTN",
    # common glycans
    "NAG", "MAN", "BMA", "FUC", "GAL", "GLC", "NDG", "A2G", "SIA", "XYS",
}


@dataclass
class Structure:
    path: str
    source: str  # "RCSB <id>" | "AlphaFold <acc>"
    has_ligands: bool
    apo: bool


def fetch_structure(dest_dir: str, pdb_id: str | None = None, uniprot: str | None = None) -> Structure:
    os.makedirs(dest_dir, exist_ok=True)
    if pdb_id:
        url = _RCSB_PDB.format(pdb=pdb_id.upper())
        path = os.path.join(dest_dir, f"{pdb_id.upper()}.pdb")
        src = f"RCSB {pdb_id.upper()}"
        apo = False
    elif uniprot:
        url = _ALPHAFOLD.format(acc=uniprot.upper())
        path = os.path.join(dest_dir, f"AF-{uniprot.upper()}.pdb")
        src = f"AlphaFold {uniprot.upper()}"
        apo = True  # AlphaFold models carry no ligands
    else:
        raise ValueError("fetch_structure needs pdb_id or uniprot")

    r = requests.get(url, headers=_UA, timeout=40, verify=_VERIFY)
    if r.status_code != 200:
        raise FileNotFoundError(f"{src}: HTTP {r.status_code}")
    with open(path, "w") as fh:
        fh.write(r.text)
    has_lig = any(
        ln.startswith("HETATM") and ln[17:20].strip() not in _NON_LIGAND for ln in r.text.splitlines()
    )
    return Structure(path=path, source=src, has_ligands=has_lig, apo=apo)


def find_bound_ligand(pdb_path: str, chain: str | None = None) -> str | None:
    """Return the CCD code of the largest non-solvent HETATM group (the likely ligand)."""
    counts: dict[str, int] = {}
    with open(pdb_path) as fh:
        for ln in fh:
            if not ln.startswith("HETATM"):
                continue
            res = ln[17:20].strip()
            if res in _NON_LIGAND:
                continue
            if chain and len(ln) > 21 and ln[21] != chain:
                continue
            counts[res] = counts.get(res, 0) + 1
    if not counts:
        return None
    # the ligand of interest has the most atoms (drug-like > single-atom ions already filtered)
    return max(counts, key=counts.get)


def ligand_smiles(ccd: str) -> str | None:
    """Resolve a CCD code to a SMILES via the RCSB chemical-component dictionary."""
    try:
        r = requests.get(_CHEMCOMP.format(ccd=ccd.upper()), headers=_UA, timeout=30, verify=_VERIFY)
        if r.status_code != 200:
            return None
        desc = r.json().get("rcsb_chem_comp_descriptor", {})
        return desc.get("SMILES_stereo") or desc.get("SMILES") or None
    except Exception:
        return None
