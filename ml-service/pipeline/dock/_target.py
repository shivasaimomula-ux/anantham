"""
Shared target preparation (acquire → receptor prep → pocket → native-ligand control).

Used by workflows #5 and #6 so they don't duplicate the #3 acquisition/pocket logic.
Returns the prepared rigid receptor, the pocket box, target metadata, and the native
ligand's SMILES (for a positive control) when a holo structure provides one.
"""
from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass

from . import acquire, prepare as prep
from .pocket import identify, Pocket
from .targets import get_target


@dataclass
class TargetPrep:
    receptor_pdbqt: str
    pocket: Pocket
    tmeta: dict
    source: str
    chain: str
    control_ccd: str | None
    control_smiles: str | None
    workdir: str


def prepare_target(
    *,
    target_key: str | None = None,
    pdb_id: str | None = None,
    uniprot: str | None = None,
    chain: str = "A",
    ligand: str | None = None,
    residues: list[int] | None = None,
    name: str | None = None,
) -> TargetPrep:
    work = tempfile.mkdtemp(prefix="target_")

    if target_key:
        tgt = get_target(target_key)
        if tgt is None:
            raise ValueError(f"unknown registered target '{target_key}'")
        pdb_path, source, chain = tgt.pdb_path, f"local {tgt.pdb_id}", tgt.chain
        tmeta = {"name": tgt.name, "uniprot": tgt.uniprot, "pdb_id": tgt.pdb_id}
        if ligand is None:
            ligand = tgt.box_ligand
    else:
        st = acquire.fetch_structure(work, pdb_id=pdb_id, uniprot=uniprot)
        pdb_path, source = st.path, st.source
        tmeta = {"name": name or (pdb_id or uniprot), "uniprot": uniprot, "pdb_id": pdb_id}
        if ligand == "auto":
            ligand = acquire.find_bound_ligand(pdb_path, chain)

    ref = None if (ligand in (None, "auto")) else ligand
    pocket = identify(pdb_path, chain, ref_ligand=ref, residues=residues)

    control_ccd = ref
    control_smiles = acquire.ligand_smiles(ref) if ref else None

    rec = prep.prepare_receptor(pdb_path, chain, os.path.join(work, "receptor.pdbqt"))
    return TargetPrep(
        receptor_pdbqt=rec, pocket=pocket, tmeta=tmeta, source=source, chain=chain,
        control_ccd=control_ccd, control_smiles=control_smiles, workdir=work,
    )
