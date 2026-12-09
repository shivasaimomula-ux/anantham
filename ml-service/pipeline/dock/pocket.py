"""
Pocket identification — the "Pocket Identification" node of #3.

Three honest strategies, in order of reliability:
  1. co-crystal ligand  — box on a bound ligand's atoms (holo structures; most drug targets).
  2. active-site residues — box on named residues' atoms (apo structures / AlphaFold models).
  3. fpocket            — geometric detection, ONLY if an `fpocket` binary is on PATH.

If none applies, it raises with an honest message rather than docking into a guessed box.
(The protocol's DiffDock blind-dock alternative needs GPU and is a separate compute step.)
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass

MIN_BOX = 18.0


@dataclass
class Pocket:
    center: list[float]
    size: list[float]
    method: str
    detail: str


def _box(xs, ys, zs, pad: float) -> tuple[list[float], list[float]]:
    center = [sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs)]
    size = [
        max(max(xs) - min(xs) + pad, MIN_BOX),
        max(max(ys) - min(ys) + pad, MIN_BOX),
        max(max(zs) - min(zs) + pad, MIN_BOX),
    ]
    return [round(c, 2) for c in center], [round(s, 2) for s in size]


def from_ligand(pdb_path: str, resname: str, chain: str | None = None, pad: float = 8.0) -> Pocket:
    xs, ys, zs = [], [], []
    with open(pdb_path) as fh:
        for ln in fh:
            if ln.startswith("HETATM") and ln[17:20].strip() == resname:
                if chain and len(ln) > 21 and ln[21] != chain:
                    continue
                xs.append(float(ln[30:38])); ys.append(float(ln[38:46])); zs.append(float(ln[46:54]))
    if not xs:
        raise ValueError(f"ligand {resname} not found")
    c, s = _box(xs, ys, zs, pad)
    return Pocket(center=c, size=s, method="co-crystal-ligand", detail=f"box on {resname} ({len(xs)} atoms)")


def from_residues(pdb_path: str, chain: str, resids: list[int], pad: float = 10.0) -> Pocket:
    want = set(resids)
    xs, ys, zs = [], [], []
    with open(pdb_path) as fh:
        for ln in fh:
            if ln.startswith("ATOM") and len(ln) > 25 and ln[21] == chain:
                try:
                    rid = int(ln[22:26])
                except ValueError:
                    continue
                if rid in want:
                    xs.append(float(ln[30:38])); ys.append(float(ln[38:46])); zs.append(float(ln[46:54]))
    if not xs:
        raise ValueError("no atoms for the given active-site residues")
    c, s = _box(xs, ys, zs, pad)
    return Pocket(center=c, size=s, method="active-site-residues", detail=f"box on residues {sorted(want)}")


def from_fpocket(pdb_path: str) -> Pocket | None:
    """Top-druggability pocket via fpocket — only if the binary is installed."""
    if not shutil.which("fpocket"):
        return None
    work = tempfile.mkdtemp(prefix="fpocket_")
    local = os.path.join(work, os.path.basename(pdb_path))
    shutil.copy(pdb_path, local)
    try:
        subprocess.run(["fpocket", "-f", local], check=True, capture_output=True, timeout=300)
    except Exception:
        return None
    out = local.replace(".pdb", "_out")
    p0 = os.path.join(out, "pockets", "pocket1_atm.pdb")
    if not os.path.exists(p0):
        return None
    xs, ys, zs = [], [], []
    with open(p0) as fh:
        for ln in fh:
            if ln.startswith(("ATOM", "HETATM")):
                xs.append(float(ln[30:38])); ys.append(float(ln[38:46])); zs.append(float(ln[46:54]))
    if not xs:
        return None
    c, s = _box(xs, ys, zs, 6.0)
    return Pocket(center=c, size=s, method="fpocket", detail="top-ranked fpocket pocket")


def identify(
    pdb_path: str,
    chain: str,
    ref_ligand: str | None = None,
    residues: list[int] | None = None,
) -> Pocket:
    if ref_ligand:
        return from_ligand(pdb_path, ref_ligand, chain)
    if residues:
        return from_residues(pdb_path, chain, residues)
    fp = from_fpocket(pdb_path)
    if fp:
        return fp
    raise ValueError(
        "no pocket anchor: provide a co-crystal ligand or active-site residues "
        "(fpocket not installed; DiffDock blind-dock needs a GPU compute host)"
    )
