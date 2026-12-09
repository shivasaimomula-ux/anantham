"""
Workflow #4 — Safety-first virtual screen.

Runs the toxicity gate (pipeline.safety) BEFORE docking: genotoxic/reactive actives are
dropped and logged with their reason; only survivors are docked (reusing the #3 engine).
This is the budget-saver + research-integrity record the protocol calls for — documented
exclusions, never hidden.

CLI:
    python -m pipeline.dock.safescreen --target nek2 --plant turmeric --spike-unsafe --out examples/nek2/nek2-safescreen.json
    python -m pipeline.dock.safescreen --pdb 5KIR --ligand RCX --names curcumin,aristolochic acid
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from ..library import WORKED_EXAMPLES, build_library
from .. import safety as safety_mod
from .engine import run as engine_run

# A real carcinogenic natural product (aromatic nitro) to demonstrate the gate working.
UNSAFE_SPIKE = {"name": "aristolochic acid"}


def run_safe_screen(actives: list[dict], *, exhaustiveness: int = 8, **target) -> dict:
    # resolve + standardise (workflow #1) so safety runs on clean neutral parents
    library = build_library(actives)
    resolved = [c for c in library["compounds"] if c.get("status") == "ok"]

    survivors: list[dict] = []
    excluded: list[dict] = []
    flagged: list[dict] = []
    for c in resolved:
        s = safety_mod.assess(c["parent_smiles"])
        rec = {"name": c["name"], "decision": s.decision, "reason": s.reason}
        if s.decision == safety_mod.EXCLUDE:
            excluded.append({**rec, "alerts": s.exclude_alerts})
        else:
            survivors.append({"name": c["name"], "smiles": c["parent_smiles"]})
            if s.decision == safety_mod.FLAG:
                flagged.append({**rec, "alerts": s.flag_alerts})

    screen = engine_run(survivors, exhaustiveness=exhaustiveness, **target) if survivors else None

    return {
        "workflow": "4 · Safety-first virtual screen (tox gate before docking)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "gate": {
            "method": safety_mod.Safety(decision="").method,
            "input": len(resolved),
            "excluded_before_docking": len(excluded),
            "flagged_but_docked": len(flagged),
            "docked": len(survivors),
        },
        "excluded": excluded,  # logged, not hidden
        "flagged": flagged,
        "honesty": {
            "gate": "transparent structural-alert gate; trained AMES/hERG/DILI models are the upgrade",
            "docking": "survivors only; predicted affinity, not measured",
        },
        "screen": screen,
    }


def _parse_args(argv):
    p = argparse.ArgumentParser(description="Anantham workflow #4 — safety-first screen")
    t = p.add_mutually_exclusive_group(required=True)
    t.add_argument("--target"); t.add_argument("--pdb"); t.add_argument("--uniprot")
    p.add_argument("--name"); p.add_argument("--chain", default="A")
    p.add_argument("--ligand"); p.add_argument("--residues")
    a = p.add_mutually_exclusive_group(required=True)
    a.add_argument("--plant"); a.add_argument("--names"); a.add_argument("--json")
    p.add_argument("--spike-unsafe", action="store_true", help="add aristolochic acid to prove the gate")
    p.add_argument("--exhaustiveness", type=int, default=8)
    p.add_argument("--out")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    if args.plant:
        actives = list(WORKED_EXAMPLES.get(args.plant.lower(), []))
        if not actives:
            print(f"no built-in example for '{args.plant}'", file=sys.stderr); return 2
    elif args.names:
        actives = [{"name": n.strip()} for n in args.names.split(",") if n.strip()]
    else:
        actives = json.load(open(args.json))
    if args.spike_unsafe:
        actives = actives + [UNSAFE_SPIKE]

    residues = [int(x) for x in args.residues.split(",")] if args.residues else None
    result = run_safe_screen(
        actives, exhaustiveness=args.exhaustiveness,
        target_key=args.target, pdb_id=args.pdb, uniprot=args.uniprot,
        chain=args.chain, ligand=args.ligand, residues=residues, name=args.name,
    )
    out = json.dumps(result, indent=2)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        open(args.out, "w").write(out)
        g = result["gate"]
        print(f"wrote {args.out}  ·  gate: {g['docked']} docked, {g['excluded_before_docking']} excluded, {g['flagged_but_docked']} flagged")
        for e in result["excluded"]:
            print(f"  EXCLUDED  {e['name']:20} — {e['reason']}")
        if result["screen"]:
            for r in sorted([x for x in result["screen"]["ranked"] if x.get("docked")], key=lambda r: r["rank"]):
                print(f"  #{r['rank']} {r['name']:22} {r['best_affinity_kcal_mol']} kcal/mol")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
