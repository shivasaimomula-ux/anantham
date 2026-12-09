"""Export committed docking worked-examples into a compact evidence index the
web app can read as reference data.

This does NOT re-run docking. It reads the already-committed, reproducible
`examples/**/*-docking.json` outputs (real AutoDock Vina runs) and distils them
into one small JSON keyed by UniProt accession, so the SvelteKit app can attach
"computed binding evidence" to a protein target without a database and without
running the heavy stack at request time.

Honesty is preserved end to end: every number carries its method label and the
index is explicitly marked pre-computed / predicted / not-measured / not-live.

Run:  python -m pipeline.export_evidence
Out:  ../src/lib/data/docking-evidence.json  (committed with the app)
"""
from __future__ import annotations

import glob
import json
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ML = os.path.dirname(HERE)
EXAMPLES = os.path.join(ML, "examples")
OUT = os.path.normpath(os.path.join(ML, "..", "src", "lib", "data", "docking-evidence.json"))

# UniProt accessions for targets whose worked example left `uniprot` null
# (the structure was fetched by PDB id). These are the canonical human entries.
_UNIPROT_BY_PDB = {
    "5KIR": "P35354",  # COX-2 / PTGS2 (human)
    "2W5A": "P51955",  # NEK2 (human)
    "3HS4": "P00918",  # carbonic anhydrase 2 (human)
    "2V5Z": "P27338",  # monoamine oxidase B (human)
    "1US0": "P15121",  # aldose reductase / AKR1B1 (human)
    "5NTP": "P51449",  # RORC / RORγt (human)
    "2HI4": "P05177",  # cytochrome P450 1A2 (human)
    "3IBD": "P20813",  # cytochrome P450 2B6 (human)
}

_HEME_CAVEAT = (
    "Heme-containing enzyme — AutoDock Vina does not model heme-iron coordination, so this "
    "is binding-pocket docking only (a metabolism/interaction signal) and indicative, not a "
    "reliable affinity ordering."
)

# Honest, per-target method caveats. Keyed by accession. These travel to the UI so a
# known scoring limitation is never hidden behind a tidy number.
_CAVEATS = {
    # CA2 is a zinc metalloenzyme; its inhibitors coordinate the catalytic Zn²⁺, a bond
    # AutoDock Vina's empirical score does not model — so Vina underscores the sulfonamide
    # control and the botanical ranking against it is indicative only, not a real ordering.
    "P00918": (
        "Zinc metalloenzyme — AutoDock Vina does not model catalytic-Zn²⁺ coordination, so "
        "it underscores the sulfonamide control (acetazolamide) and the ranking here is "
        "indicative only, not a reliable ordering."
    ),
    "P05177": _HEME_CAVEAT,  # CYP1A2
    "P20813": _HEME_CAVEAT,  # CYP2B6
}


def _affinity(entry: dict) -> float | None:
    v = entry.get("best_affinity_kcal_mol")
    return round(float(v), 2) if isinstance(v, (int, float)) else None


def _distil(doc: dict) -> dict | None:
    """Turn one *-docking.json into one target evidence record, or None."""
    tg = doc.get("target") or {}
    accession = tg.get("uniprot") or _UNIPROT_BY_PDB.get(tg.get("pdb_id") or "")
    if not accession:
        return None  # cannot anchor to a protein target without an accession

    ranked = [r for r in (doc.get("ranked") or []) if _affinity(r) is not None]
    ligands = [
        {"name": r.get("name"), "affinity": _affinity(r), "modes": (r.get("modes_kcal_mol") or [])[:3]}
        for r in ranked
    ]
    # Best (most negative) botanical ligand — the headline the app can always show.
    best = min(ligands, key=lambda x: x["affinity"]) if ligands else None

    control = doc.get("positive_control") or None
    control_out = None
    if control and _affinity(control) is not None:
        control_out = {"name": control.get("name"), "affinity": _affinity(control)}

    # Did the native control re-dock at least as strongly as the best botanical? When it
    # does NOT, the UI should not imply the botanical "beats the drug" (often a scoring
    # artefact, see _CAVEATS). More-negative = stronger.
    control_outranked = bool(control_out and best and best["affinity"] < control_out["affinity"])

    eng = doc.get("engine") or {}
    pocket = doc.get("pocket") or doc.get("box") or {}
    return {
        "accession": accession,
        "name": tg.get("name"),
        "pdbId": tg.get("pdb_id"),
        "chain": tg.get("chain"),
        "engine": eng.get("docking"),
        "exhaustiveness": eng.get("exhaustiveness"),
        "seed": eng.get("seed"),
        "pocketSource": pocket.get("method") or ("co-crystal-ligand" if pocket.get("ref_atoms") else None),
        "control": control_out,
        "controlOutranked": control_outranked,
        "best": best,
        "ligands": ligands,
        "caveat": _CAVEATS.get(accession),
        "generatedAt": doc.get("generated_at"),
        # The honesty contract, carried verbatim to the UI.
        "label": "predicted docking affinity (kcal/mol) — NOT a measured Kd/IC50",
    }


def build() -> dict:
    targets: dict[str, dict] = {}
    files = sorted(glob.glob(os.path.join(EXAMPLES, "**", "*-docking.json"), recursive=True))
    for f in files:
        try:
            doc = json.load(open(f))
        except Exception:
            continue
        rec = _distil(doc)
        if not rec:
            continue
        if not rec["ligands"]:
            # No botanical ligand produced a pose in this pocket (e.g. the query is too
            # large to fit a box built on a small co-crystal ligand). Nothing honest to
            # show — skip rather than emit an evidence record with no evidence.
            continue
        # If two runs cover the same target, keep the one with more ligands.
        prev = targets.get(rec["accession"])
        if prev is None or len(rec["ligands"]) > len(prev["ligands"]):
            rec["source"] = os.path.relpath(f, ML)
            targets[rec["accession"]] = rec

    return {
        "schema": "anantam.docking-evidence/1",
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "provenance": {
            "kind": "pre-computed",
            "live": False,
            "measured": False,
            "note": (
                "Structure-based docking is a minutes-per-ligand computation, not a "
                "live per-request call. These are real AutoDock Vina runs committed as "
                "reproducible worked examples (fixed seed) and exported here as reference "
                "evidence — predicted affinities, never measured binding constants."
            ),
        },
        "targets": targets,
    }


def main() -> None:
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(data, fh, indent=2, sort_keys=False)
        fh.write("\n")
    n = len(data["targets"])
    print(f"wrote {OUT}")
    print(f"targets: {n}")
    for acc, rec in data["targets"].items():
        best = rec.get("best") or {}
        ctl = rec.get("control") or {}
        print(f"  {acc}  {rec['name']}  best={best.get('name')} {best.get('affinity')}  control={ctl.get('affinity')}  ligands={len(rec['ligands'])}")


if __name__ == "__main__":
    main()
