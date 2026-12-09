"""
Workflow #1 — Compound Library Construction + ADMET Filtering (ROOT dependency).

Pipeline:  resolve → standardise + protonate → exact physchem/druglikeness →
           ADMET labelling → filter/branch → emit a clean SMILES library.

Output is the feedstock every downstream workflow (#2 NEK2 prototype, #3 screening,
#4 safety-first, #6 hit-finding) consumes. Each compound carries its provenance and
per-field honesty labels; the branch (`pass` / `needs_excipient` / `excluded`) is the
exact hand-off point into phase-two excipient pairing.

CLI:
    python -m pipeline.library --plant turmeric            # built-in worked example
    python -m pipeline.library --names curcumin,quercetin  # resolve names live
    python -m pipeline.library --json actives.json         # [{"name","smiles?"}...]
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone

from . import admet as admet_mod
from . import descriptors as desc_mod
from .resolve import resolve
from .standardize import standardize

# Built-in worked example: turmeric's principal known actives (names only; resolved live).
# Names, not structures, so the resolver is genuinely exercised.
WORKED_EXAMPLES: dict[str, list[dict]] = {
    "turmeric": [
        {"name": "curcumin"},
        {"name": "demethoxycurcumin"},
        {"name": "bisdemethoxycurcumin"},
        {"name": "ar-turmerone"},
        {"name": "turmerone"},
    ],
}


def build_library(actives: list[dict]) -> dict:
    compounds = []
    counts = {admet_mod.PASS: 0, admet_mod.NEEDS_EXCIPIENT: 0, admet_mod.EXCLUDED: 0, "unresolved": 0}

    for cand in resolve(actives):
        if not cand.smiles:
            counts["unresolved"] += 1
            compounds.append(
                {"name": cand.name, "provenance": cand.provenance, "status": "unresolved",
                 "reason": cand.reason}
            )
            continue

        std = standardize(cand.smiles)
        if not std.ok:
            counts["unresolved"] += 1
            compounds.append(
                {"name": cand.name, "provenance": cand.provenance, "status": "unparseable",
                 "input_smiles": cand.smiles, "reason": std.reason}
            )
            continue

        d = desc_mod.compute(std.parent_smiles)
        if d is None:
            counts["unresolved"] += 1
            compounds.append(
                {"name": cand.name, "provenance": cand.provenance, "status": "unparseable",
                 "reason": "descriptor computation failed"}
            )
            continue

        a = admet_mod.score(d)
        counts[a.decision] += 1
        compounds.append(
            {
                "name": cand.name,
                "provenance": cand.provenance,
                "cid": cand.cid,
                "status": "ok",
                "parent_smiles": std.parent_smiles,
                "protonated_smiles": std.protonated_smiles,
                "protonation": std.protonation_method,
                "inchikey": std.inchikey,
                "descriptors": asdict(d),
                "admet": asdict(a),
                "decision": a.decision,
            }
        )

    resolved = [c for c in compounds if c.get("status") == "ok"]
    return {
        "workflow": "1 · Compound Library Construction + ADMET Filtering",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_count": len(actives),
        "resolved_count": len(resolved),
        "branch_counts": counts,
        "honesty": {
            "physchem": "computed:rdkit (exact)",
            "solubility": "estimate:ESOL (published equation, not a trained model)",
            "absorption": "estimate:TPSA-%ABS (published equation)",
            "trained_models": "not wired yet — label stays 'estimate' until a model ships",
        },
        # phase-two hand-off queues
        "to_formulation": [c["name"] for c in resolved if c["decision"] == admet_mod.PASS],
        "needs_excipient": [c["name"] for c in resolved if c["decision"] == admet_mod.NEEDS_EXCIPIENT],
        "excluded_flagged": [c["name"] for c in resolved if c["decision"] == admet_mod.EXCLUDED],
        "liability_flagged": [
            {"name": c["name"], "liabilities": c["admet"]["liabilities"]}
            for c in resolved if c["admet"]["liabilities"]
        ],
        "compounds": compounds,
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Anantham workflow #1 — compound library + ADMET")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--plant", help="built-in worked example (e.g. turmeric)")
    g.add_argument("--names", help="comma-separated compound names, resolved live")
    g.add_argument("--json", help="path to JSON list of {name, smiles?}")
    p.add_argument("--out", help="write result JSON here (default: stdout)")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    if args.plant:
        key = args.plant.lower()
        if key not in WORKED_EXAMPLES:
            print(f"no built-in example for '{args.plant}'; known: {list(WORKED_EXAMPLES)}", file=sys.stderr)
            return 2
        actives = WORKED_EXAMPLES[key]
    elif args.names:
        actives = [{"name": n.strip()} for n in args.names.split(",") if n.strip()]
    else:
        with open(args.json) as fh:
            actives = json.load(fh)

    result = build_library(actives)
    out = json.dumps(result, indent=2)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(out)
        print(f"wrote {args.out}  ·  resolved {result['resolved_count']}/{result['input_count']}  ·  branches {result['branch_counts']}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
