"""
Workflow #5 — Screen & rescore.

Docks the #1 library with AutoDock Vina, then rescores each top pose with the Vinardo
scoring function. Every hit carries TWO predicted scores and a consensus rank — the
credibility fix for "unlabelled scores": two named methods and an honest spread.

The CNN rescorers in the protocol (GNINA, DiffDock) need a GPU; they are the upgrade and
are flagged, not faked. Vina + Vinardo both run on CPU here.

CLI:
    python -m pipeline.dock.rescore_screen --target nek2 --plant turmeric --out examples/nek2/nek2-rescore.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from ..library import WORKED_EXAMPLES, build_library
from . import prepare as prep, vina_dock
from ._target import prepare_target


def _one(rec: str, name: str, smiles: str, box, work: str, exhaustiveness: int) -> dict:
    lig = os.path.join(work, f"{name.replace('/', '_').replace(' ', '_')}.pdbqt")
    if not prep.prepare_ligand(smiles, lig):
        return {"name": name, "docked": False, "reason": "3D embedding failed"}
    r = vina_dock.dock_rescore(rec, lig, box.center, box.size, exhaustiveness=exhaustiveness)
    if not r.ok:
        return {"name": name, "docked": False, "reason": r.reason}
    return {"name": name, "docked": True, "vina_kcal_mol": r.vina, "vinardo_kcal_mol": r.vinardo,
            "method": r.method}


def run_rescore(actives: list[dict], *, exhaustiveness: int = 8, **target) -> dict:
    tp = prepare_target(**target)
    library = build_library(actives)
    resolved = [c for c in library["compounds"] if c.get("status") == "ok"]

    control = None
    if tp.control_smiles:
        control = _one(tp.receptor_pdbqt, f"{tp.control_ccd} (native, control)",
                       tp.control_smiles, tp.pocket, tp.workdir, exhaustiveness)

    results = [_one(tp.receptor_pdbqt, c["name"], c["protonated_smiles"], tp.pocket, tp.workdir, exhaustiveness)
               for c in resolved]

    docked = [r for r in results if r.get("docked")]
    # consensus = sum of the two per-score ranks (lower is better)
    by_vina = sorted(docked, key=lambda r: r["vina_kcal_mol"])
    by_vinardo = sorted(docked, key=lambda r: r["vinardo_kcal_mol"])
    rv = {r["name"]: i + 1 for i, r in enumerate(by_vina)}
    rd = {r["name"]: i + 1 for i, r in enumerate(by_vinardo)}
    for r in docked:
        r["rank_vina"] = rv[r["name"]]
        r["rank_vinardo"] = rd[r["name"]]
        r["consensus_score"] = rv[r["name"]] + rd[r["name"]]
    docked.sort(key=lambda r: (r["consensus_score"], r["vina_kcal_mol"]))
    for i, r in enumerate(docked):
        r["consensus_rank"] = i + 1

    return {
        "workflow": "5 · Screen & rescore (Vina + Vinardo consensus)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target": {**tp.tmeta, "chain": tp.chain, "structure_source": tp.source},
        "pocket": {"method": tp.pocket.method, "detail": tp.pocket.detail,
                   "center": tp.pocket.center, "size": tp.pocket.size},
        "engine": {"docking": vina_dock.VINA_VERSION, "rescore": "Vinardo", "seed": vina_dock.SEED,
                   "exhaustiveness": exhaustiveness},
        "honesty": {
            "scores": "BOTH Vina and Vinardo are predicted docking scores (kcal/mol), not measured",
            "consensus": "rank = sum of the two per-score ranks; agreement is the signal",
            "cnn_rescore": "GNINA/DiffDock CNN rescoring needs a GPU — the upgrade, not faked",
        },
        "positive_control": control,
        "ranked": docked + [r for r in results if not r.get("docked")],
    }


def _parse_args(argv):
    p = argparse.ArgumentParser(description="Anantham workflow #5 — screen & rescore")
    t = p.add_mutually_exclusive_group(required=True)
    t.add_argument("--target"); t.add_argument("--pdb"); t.add_argument("--uniprot")
    p.add_argument("--name"); p.add_argument("--chain", default="A")
    p.add_argument("--ligand"); p.add_argument("--residues")
    a = p.add_mutually_exclusive_group(required=True)
    a.add_argument("--plant"); a.add_argument("--names"); a.add_argument("--json")
    p.add_argument("--exhaustiveness", type=int, default=8)
    p.add_argument("--out")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    if args.plant:
        actives = WORKED_EXAMPLES.get(args.plant.lower())
        if not actives:
            print(f"no built-in example for '{args.plant}'", file=sys.stderr); return 2
    elif args.names:
        actives = [{"name": n.strip()} for n in args.names.split(",") if n.strip()]
    else:
        actives = json.load(open(args.json))

    residues = [int(x) for x in args.residues.split(",")] if args.residues else None
    result = run_rescore(actives, exhaustiveness=args.exhaustiveness, target_key=args.target,
                         pdb_id=args.pdb, uniprot=args.uniprot, chain=args.chain,
                         ligand=args.ligand, residues=residues, name=args.name)
    out = json.dumps(result, indent=2)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        open(args.out, "w").write(out)
        print(f"wrote {args.out}  ·  target {result['target']['name']}")
        c = result["positive_control"]
        if c and c.get("docked"):
            print(f"  control {c['name']}: Vina {c['vina_kcal_mol']} / Vinardo {c['vinardo_kcal_mol']}")
        for r in [x for x in result["ranked"] if x.get("docked")]:
            print(f"  #{r['consensus_rank']} {r['name']:22} Vina {r['vina_kcal_mol']:>6} / Vinardo {r['vinardo_kcal_mol']:>6}  (v{r['rank_vina']}/vd{r['rank_vinardo']})")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
