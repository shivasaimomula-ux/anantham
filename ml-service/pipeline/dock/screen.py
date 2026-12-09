"""
Workflow #2 — NEK2 structure-based virtual screen (the protocol's prototype).

End to end: workflow #1 builds the natural-product candidate library (this is the
"swap REINVENT4 generation → Candidate Library" node); each resolved active is docked
into the NEK2 ATP pocket with AutoDock Vina; a native-ligand (ADP) re-dock is run as a
positive control. Output is a ranked table of PREDICTED affinities, each labelled.

CLI:
    python -m pipeline.dock.screen --target nek2 --plant turmeric --out examples/nek2/nek2-docking.json
    python -m pipeline.dock.screen --target nek2 --names curcumin,quercetin
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

from ..library import WORKED_EXAMPLES, build_library
from . import prepare as prep
from . import vina_dock
from .targets import get_target

# Native ligand for the positive control (ADP).
ADP_SMILES = "Nc1ncnc2c1ncn2C1OC(COP(=O)(O)OP(=O)(O)O)C(O)C1O"


def run_screen(target_key: str, actives: list[dict], exhaustiveness: int = 8) -> dict:
    tgt = get_target(target_key)
    if tgt is None:
        raise ValueError(f"unknown target '{target_key}'")
    if not os.path.exists(tgt.pdb_path):
        raise FileNotFoundError(f"structure not found: {tgt.pdb_path}")

    # #1 candidate library (resolve + standardise + protonate + ADMET branch)
    library = build_library(actives)
    resolved = [c for c in library["compounds"] if c.get("status") == "ok"]

    work = tempfile.mkdtemp(prefix="nek2dock_")
    rec = prep.prepare_receptor(tgt.pdb_path, tgt.chain, os.path.join(work, "receptor.pdbqt"))
    box = prep.box_from_ligand(tgt.pdb_path, tgt.box_ligand)

    def _dock_smiles(name: str, smiles: str) -> dict:
        lig = os.path.join(work, f"{name.replace('/', '_')}.pdbqt")
        if not prep.prepare_ligand(smiles, lig):
            return {"name": name, "docked": False, "reason": "3D embedding failed"}
        r = vina_dock.dock(rec, lig, box.center, box.size, exhaustiveness=exhaustiveness)
        if not r.ok:
            return {"name": name, "docked": False, "reason": r.reason}
        return {
            "name": name,
            "docked": True,
            "best_affinity_kcal_mol": r.best_affinity,
            "modes_kcal_mol": r.modes,
            "method": r.method,
            "label": r.label,
        }

    # positive control: re-dock the native ligand
    control = _dock_smiles("ADP (native, control)", ADP_SMILES)

    results = []
    for c in resolved:
        d = _dock_smiles(c["name"], c["protonated_smiles"])
        # carry the #1 ADMET branch alongside the docking prediction
        d["phase1_decision"] = c["decision"]
        d["qed"] = c["descriptors"]["qed"]
        results.append(d)

    docked = [r for r in results if r.get("docked")]
    docked.sort(key=lambda r: r["best_affinity_kcal_mol"])  # most negative first
    rank = {r["name"]: i + 1 for i, r in enumerate(docked)}
    for r in results:
        r["rank"] = rank.get(r["name"])

    return {
        "workflow": "2 · NEK2 structure-based virtual screen (prototype)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target": {
            "name": tgt.name,
            "uniprot": tgt.uniprot,
            "pdb_id": tgt.pdb_id,
            "chain": tgt.chain,
            "pocket": f"box on crystallographic {tgt.box_ligand}",
            "note": tgt.note,
        },
        "box": {"center": box.center, "size": box.size, "ref_atoms": box.ref_atoms},
        "engine": {
            "docking": vina_dock.VINA_VERSION,
            "exhaustiveness": exhaustiveness,
            "seed": vina_dock.SEED,
            "ligand_3d": f"RDKit ETKDGv3 seed {prep.SEED} + MMFF",
            "receptor": f"OpenBabel, protonated pH {prep.PH}, rigid",
        },
        "honesty": {
            "scores": "predicted docking affinity (kcal/mol) — NOT measured Kd/IC50",
            "free_energy": "MM-GB/PBSA rescoring is a further step; not computed here, not faked",
            "control": "native ligand ADP re-docked as a positive control",
        },
        "positive_control": control,
        "ranked": results,
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Anantham workflow #2 — NEK2 virtual screen")
    p.add_argument("--target", default="nek2")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--plant", help="built-in worked example (e.g. turmeric)")
    g.add_argument("--names", help="comma-separated compound names")
    g.add_argument("--json", help="JSON list of {name, smiles?}")
    p.add_argument("--exhaustiveness", type=int, default=8)
    p.add_argument("--out")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    if args.plant:
        key = args.plant.lower()
        if key not in WORKED_EXAMPLES:
            print(f"no built-in example for '{args.plant}'", file=sys.stderr)
            return 2
        actives = WORKED_EXAMPLES[key]
    elif args.names:
        actives = [{"name": n.strip()} for n in args.names.split(",") if n.strip()]
    else:
        with open(args.json) as fh:
            actives = json.load(fh)

    result = run_screen(args.target, actives, exhaustiveness=args.exhaustiveness)
    out = json.dumps(result, indent=2)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(out)
        best = [r for r in result["ranked"] if r.get("docked")]
        print(f"wrote {args.out}  ·  docked {len(best)}/{len(result['ranked'])}  ·  "
              f"control(ADP)={result['positive_control'].get('best_affinity_kcal_mol')} kcal/mol")
        for r in best:
            print(f"  #{r['rank']} {r['name']:22} {r['best_affinity_kcal_mol']} kcal/mol  ({r['phase1_decision']})")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
