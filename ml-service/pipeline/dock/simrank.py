"""
Workflow #8 — Dock, simulate, rank.

Docks the #1 library, then reranks by a blend of predicted affinity and pose stability.
Stability comes from a real MD backend when one is configured (`simulate.md_available()`);
otherwise from the transparent docking-derived proxy — always labelled `md: false`.

CLI:
    python -m pipeline.dock.simrank --target nek2 --plant turmeric --out examples/nek2/nek2-simrank.json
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
from . import simulate


def run_simrank(actives: list[dict], *, exhaustiveness: int = 8, **target) -> dict:
    tp = prepare_target(**target)
    library = build_library(actives)
    resolved = [c for c in library["compounds"] if c.get("status") == "ok"]
    backend = simulate.md_available()

    rows = []
    for c in resolved:
        lig = os.path.join(tp.workdir, f"{c['name'].replace('/', '_').replace(' ', '_')}.pdbqt")
        if not prep.prepare_ligand(c["protonated_smiles"], lig):
            rows.append({"name": c["name"], "docked": False, "reason": "3D embedding failed"})
            continue
        r = vina_dock.dock(tp.receptor_pdbqt, lig, tp.pocket.center, tp.pocket.size, exhaustiveness=exhaustiveness)
        if not r.ok:
            rows.append({"name": c["name"], "docked": False, "reason": r.reason})
            continue
        rot = c["descriptors"]["rotatable_bonds"]
        stab = simulate.run_md(tp.receptor_pdbqt, lig) if backend else simulate.stability_proxy(r.modes, rot)
        combined = round(r.best_affinity - 0.5 * stab.index, 2)  # reward stable poses
        rows.append({
            "name": c["name"], "docked": True,
            "affinity_kcal_mol": r.best_affinity,
            "stability_index": stab.index, "stability_md": stab.md,
            "stability_method": stab.method, "stability_components": stab.components,
            "combined_score": combined,
        })

    docked = sorted([r for r in rows if r.get("docked")], key=lambda r: r["combined_score"])
    for i, r in enumerate(docked):
        r["rank"] = i + 1

    return {
        "workflow": "8 · Dock, simulate, rank (stability rerank)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target": {**tp.tmeta, "chain": tp.chain, "structure_source": tp.source},
        "pocket": {"method": tp.pocket.method, "detail": tp.pocket.detail},
        "engine": {"docking": vina_dock.VINA_VERSION, "seed": vina_dock.SEED, "exhaustiveness": exhaustiveness},
        "stability": {
            "md_backend": backend or "none (proxy used)",
            "md": bool(backend),
            "note": ("real MD" if backend else
                     "transparent docking-derived proxy — NOT molecular dynamics; "
                     "true MD (GROMACS/OpenMM, GPU) is the compute-service upgrade"),
        },
        "honesty": {
            "affinity": "predicted docking affinity, not measured",
            "stability": "proxy indicator unless md_backend is real; never a faked trajectory",
            "combined": "combined_score = affinity − 0.5·stability_index (stability breaks ties)",
        },
        "ranked": docked + [r for r in rows if not r.get("docked")],
    }


def _parse_args(argv):
    p = argparse.ArgumentParser(description="Anantham workflow #8 — dock, simulate, rank")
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
    result = run_simrank(actives, exhaustiveness=args.exhaustiveness, target_key=args.target,
                        pdb_id=args.pdb, uniprot=args.uniprot, chain=args.chain,
                        ligand=args.ligand, residues=residues, name=args.name)
    out = json.dumps(result, indent=2)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        open(args.out, "w").write(out)
        print(f"wrote {args.out}  ·  target {result['target']['name']}  ·  stability: {result['stability']['md_backend']}")
        for r in [x for x in result["ranked"] if x.get("docked")]:
            print(f"  #{r['rank']} {r['name']:22} aff {r['affinity_kcal_mol']:>6}  stab {r['stability_index']}  → combined {r['combined_score']}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
