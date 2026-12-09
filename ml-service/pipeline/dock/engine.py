"""
Workflow #3 — reusable "target-in → ranked-plant-actives-out" virtual-screening engine.

Generalises the NEK2 prototype (#2): acquire ANY target (PDB id → RCSB, or UniProt →
AlphaFold), identify the pocket (co-crystal ligand / active-site residues / fpocket),
dock the workflow-#1 natural-product library with AutoDock Vina, and return a ranked
table whose scores are meant to populate the Target Network binding-evidence field.

CLI:
    python -m pipeline.dock.engine --pdb 5KIR --ligand auto --plant turmeric --out examples/cox2/cox2-docking.json
    python -m pipeline.dock.engine --uniprot P51955 --residues 120,13,33 --names curcumin
    python -m pipeline.dock.engine --target nek2 --plant turmeric          # registered target
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

from ..library import WORKED_EXAMPLES, build_library
from . import acquire, prepare as prep, vina_dock
from .pocket import identify, from_ligand
from .targets import get_target


def _dock_one(receptor: str, name: str, smiles: str, box, work: str, exhaustiveness: int) -> dict:
    lig = os.path.join(work, f"{name.replace('/', '_').replace(' ', '_')}.pdbqt")
    if not prep.prepare_ligand(smiles, lig):
        return {"name": name, "docked": False, "reason": "3D embedding failed"}
    r = vina_dock.dock(receptor, lig, box.center, box.size, exhaustiveness=exhaustiveness)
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


def run(
    actives: list[dict],
    *,
    target_key: str | None = None,
    pdb_id: str | None = None,
    uniprot: str | None = None,
    chain: str = "A",
    ligand: str | None = None,  # CCD code, "auto", or None
    residues: list[int] | None = None,
    name: str | None = None,
    exhaustiveness: int = 8,
) -> dict:
    work = tempfile.mkdtemp(prefix="screen_")
    control_ccd: str | None = None
    control_smiles: str | None = None

    # ── acquire structure + resolve target metadata ───────────────────────────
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

    # ── pocket identification ─────────────────────────────────────────────────
    ref = None if (ligand in (None, "auto")) else ligand
    pocket = identify(pdb_path, chain, ref_ligand=ref, residues=residues)

    # ── native-ligand positive control (if we have a bound ligand) ────────────
    if ref:
        control_ccd = ref
        control_smiles = acquire.ligand_smiles(ref)

    # ── receptor prep ─────────────────────────────────────────────────────────
    rec = prep.prepare_receptor(pdb_path, chain, os.path.join(work, "receptor.pdbqt"))

    # ── #1 candidate library ─────────────────────────────────────────────────
    library = build_library(actives)
    resolved = [c for c in library["compounds"] if c.get("status") == "ok"]

    # ── control + screen ──────────────────────────────────────────────────────
    control = None
    if control_smiles:
        control = _dock_one(rec, f"{control_ccd} (native, control)", control_smiles, pocket, work, exhaustiveness)

    results = []
    for c in resolved:
        d = _dock_one(rec, c["name"], c["protonated_smiles"], pocket, work, exhaustiveness)
        d["phase1_decision"] = c["decision"]
        d["qed"] = c["descriptors"]["qed"]
        results.append(d)

    docked = sorted([r for r in results if r.get("docked")], key=lambda r: r["best_affinity_kcal_mol"])
    rank = {r["name"]: i + 1 for i, r in enumerate(docked)}
    for r in results:
        r["rank"] = rank.get(r["name"])

    return {
        "workflow": "3 · target-in → ranked-plant-actives-out virtual screen",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target": {**tmeta, "chain": chain, "structure_source": source},
        "pocket": {"method": pocket.method, "detail": pocket.detail,
                   "center": pocket.center, "size": pocket.size},
        "engine": {
            "docking": vina_dock.VINA_VERSION,
            "exhaustiveness": exhaustiveness,
            "seed": vina_dock.SEED,
            "ligand_3d": f"RDKit ETKDGv3 seed {prep.SEED} + MMFF",
            "receptor": f"OpenBabel, protonated pH {prep.PH}, rigid",
        },
        "honesty": {
            "scores": "predicted docking affinity (kcal/mol) — NOT measured Kd/IC50",
            "free_energy": "MM-GB/PBSA rescoring not computed here, not faked",
            "control": "native co-crystal ligand re-docked as a positive control, when present",
        },
        "positive_control": control,
        "ranked": results,
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Anantham workflow #3 — generic virtual screen")
    t = p.add_mutually_exclusive_group(required=True)
    t.add_argument("--target", help="registered target key (e.g. nek2)")
    t.add_argument("--pdb", help="PDB id to fetch from RCSB")
    t.add_argument("--uniprot", help="UniProt accession → AlphaFold model")
    p.add_argument("--name", help="display name for an ad-hoc target")
    p.add_argument("--chain", default="A")
    p.add_argument("--ligand", help="CCD code of the pocket ligand, or 'auto'")
    p.add_argument("--residues", help="comma-separated active-site residue numbers")
    a = p.add_mutually_exclusive_group(required=True)
    a.add_argument("--plant", help="built-in worked example (e.g. turmeric)")
    a.add_argument("--names", help="comma-separated compound names")
    a.add_argument("--json", help="JSON list of {name, smiles?}")
    p.add_argument("--exhaustiveness", type=int, default=8)
    p.add_argument("--out")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    if args.plant:
        actives = WORKED_EXAMPLES.get(args.plant.lower())
        if not actives:
            print(f"no built-in example for '{args.plant}'", file=sys.stderr)
            return 2
    elif args.names:
        actives = [{"name": n.strip()} for n in args.names.split(",") if n.strip()]
    else:
        with open(args.json) as fh:
            actives = json.load(fh)

    residues = [int(x) for x in args.residues.split(",")] if args.residues else None
    result = run(
        actives,
        target_key=args.target,
        pdb_id=args.pdb,
        uniprot=args.uniprot,
        chain=args.chain,
        ligand=args.ligand,
        residues=residues,
        name=args.name,
        exhaustiveness=args.exhaustiveness,
    )
    out = json.dumps(result, indent=2)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w") as fh:
            fh.write(out)
        docked = [r for r in result["ranked"] if r.get("docked")]
        ctrl = result["positive_control"]
        cs = f"{ctrl.get('best_affinity_kcal_mol')} ({ctrl['name']})" if ctrl else "none"
        print(f"wrote {args.out}  ·  target {result['target']['name']}  ·  pocket {result['pocket']['method']}")
        print(f"  control: {cs}")
        for r in docked:
            print(f"  #{r['rank']} {r['name']:24} {r['best_affinity_kcal_mol']} kcal/mol  ({r['phase1_decision']})")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
