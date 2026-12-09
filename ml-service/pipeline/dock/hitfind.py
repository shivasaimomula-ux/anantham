"""
Workflow #6 — Hit-finding, end to end.

The compact production pipeline: pocket → AutoDock Vina docking → ADMET gate, with the
ADMET branch routing each docked hit into phase two:

  * `pass`            → formulation-ready queue (predicted good absorption).
  * `needs_excipient` → excipient-screen queue (poor predicted absorption → ALCHEMI/phase two).

This is the branch point the protocol calls the hand-off into excipient pairing. Pocket
identification reuses #3 (co-crystal ligand / residues; fpocket if installed).

CLI:
    python -m pipeline.dock.hitfind --target nek2 --names curcumin,quercetin,rutin --out examples/nek2/nek2-hitfind.json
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


def _dock(rec: str, name: str, smiles: str, box, work: str, exhaustiveness: int):
    lig = os.path.join(work, f"{name.replace('/', '_').replace(' ', '_')}.pdbqt")
    if not prep.prepare_ligand(smiles, lig):
        return None
    r = vina_dock.dock(rec, lig, box.center, box.size, exhaustiveness=exhaustiveness)
    return r.best_affinity if r.ok else None


def run_hitfind(actives: list[dict], *, exhaustiveness: int = 8, **target) -> dict:
    tp = prepare_target(**target)
    library = build_library(actives)
    resolved = [c for c in library["compounds"] if c.get("status") == "ok"]

    hits = []
    for c in resolved:
        aff = _dock(tp.receptor_pdbqt, c["name"], c["protonated_smiles"], tp.pocket, tp.workdir, exhaustiveness)
        hits.append({
            "name": c["name"],
            "affinity_kcal_mol": aff,
            "admet_decision": c["decision"],  # pass | needs_excipient
            "esol_logS": c["admet"]["esol_logS"],
            "pct_absorption": c["admet"]["pct_absorption"],
            "qed": c["descriptors"]["qed"],
        })

    docked = [h for h in hits if h["affinity_kcal_mol"] is not None]
    docked.sort(key=lambda h: h["affinity_kcal_mol"])
    for i, h in enumerate(docked):
        h["rank"] = i + 1

    formulation_ready = [h["name"] for h in docked if h["admet_decision"] == "pass"]
    needs_excipient = [h["name"] for h in docked if h["admet_decision"] == "needs_excipient"]

    return {
        "workflow": "6 · Hit-finding end to end (pocket → Vina → ADMET branch)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target": {**tp.tmeta, "chain": tp.chain, "structure_source": tp.source},
        "pocket": {"method": tp.pocket.method, "detail": tp.pocket.detail},
        "engine": {"docking": vina_dock.VINA_VERSION, "seed": vina_dock.SEED, "exhaustiveness": exhaustiveness},
        "honesty": {
            "scores": "predicted docking affinity, not measured",
            "routing": "ADMET branch from workflow #1 (computed physchem + ESOL/TPSA estimates)",
        },
        # the phase-two hand-off
        "phase_two": {
            "formulation_ready": formulation_ready,  # good absorption → straight to formulation
            "needs_excipient": needs_excipient,      # poor absorption → excipient screen
        },
        "hits": docked + [{"name": h["name"], "affinity_kcal_mol": None} for h in hits if h["affinity_kcal_mol"] is None],
    }


def _parse_args(argv):
    p = argparse.ArgumentParser(description="Anantham workflow #6 — hit-finding end to end")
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
    result = run_hitfind(actives, exhaustiveness=args.exhaustiveness, target_key=args.target,
                        pdb_id=args.pdb, uniprot=args.uniprot, chain=args.chain,
                        ligand=args.ligand, residues=residues, name=args.name)
    out = json.dumps(result, indent=2)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        open(args.out, "w").write(out)
        print(f"wrote {args.out}  ·  target {result['target']['name']}")
        for h in [x for x in result["hits"] if x.get("affinity_kcal_mol") is not None]:
            print(f"  #{h['rank']} {h['name']:14} {h['affinity_kcal_mol']:>6} kcal/mol  ·  %abs {h['pct_absorption']:>5}  → {h['admet_decision']}")
        print(f"  → formulation-ready: {result['phase_two']['formulation_ready']}")
        print(f"  → needs-excipient:   {result['phase_two']['needs_excipient']}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
