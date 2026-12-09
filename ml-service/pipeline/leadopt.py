"""
Workflow #7 — Lead optimisation for DELIVERY (not de-novo invention).

For a known plant active, find real near-analogs (live PubChem 2-D similarity) and rank
them by predicted *delivery improvement* — better absorption/solubility (the #1 ADMET
estimates) while staying a close structural tweak (Morgan r=2/2048 Tanimoto). This matches
Anantham's thesis: known actives, solved for bioavailability — not new molecules.

Honesty:
  * analogs are REAL PubChem compounds (not generated) — `source: pubchem`.
  * delivery metrics are the workflow-#1 estimates (ESOL / TPSA %ABS), labelled as such.
  * activity retention is INFERRED from structural similarity (Tanimoto), NOT measured.
  * binding free energy (MM-GB/PBSA) and the named learned models (KERMT/MegaMolBART) are
    the upgrade; nothing is presented as a measured endpoint. REINVENT4 de-novo generation
    is deliberately omitted.
"""
from __future__ import annotations

import os
import time
import urllib.parse as _url

import requests
from rdkit import Chem
from rdkit.Chem import AllChem, DataStructs

from . import admet as admet_mod
from . import descriptors as desc_mod
from .resolve import resolve_one
from .standardize import standardize

_CA = "/root/.ccr/ca-bundle.crt"
_VERIFY = _CA if os.path.exists(_CA) else True
_UA = {"User-Agent": "Anantham/1.0 (open medicinal-plant informatics)"}
_PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"


def _morgan(smiles: str):
    m = Chem.MolFromSmiles(smiles)
    return AllChem.GetMorganFingerprintAsBitVect(m, 2, nBits=2048) if m else None


def _chembl_similar(smiles: str, threshold: int, limit: int) -> list[dict]:
    """ChEMBL 2-D similarity (reliable; returns SMILES directly) → [{name, smiles}]."""
    try:
        url = (f"https://www.ebi.ac.uk/chembl/api/data/similarity/"
               f"{_url.quote(smiles, safe='')}/{threshold}?format=json&limit={limit}")
        r = requests.get(url, headers=_UA, timeout=50, verify=_VERIFY)
        if r.status_code != 200:
            return []
        out = []
        for m in r.json().get("molecules", []):
            s = (m.get("molecule_structures") or {}).get("canonical_smiles")
            if s:
                out.append({"cid": None, "name": m.get("pref_name") or m.get("molecule_chembl_id"), "smiles": s})
        return out
    except Exception:
        return []


def _pubchem_similar(cid: int, threshold: int, max_records: int) -> list[dict]:
    """PubChem fast 2-D similarity by CID (retried — the service is transiently busy)."""
    cids: list[int] = []
    for attempt in range(4):
        try:
            r = requests.get(
                f"{_PUBCHEM}/compound/fastsimilarity_2d/cid/{cid}/cids/JSON"
                f"?Threshold={threshold}&MaxRecords={max_records}",
                headers=_UA, timeout=90, verify=_VERIFY,
            )
            if r.status_code == 200:
                cids = r.json().get("IdentifierList", {}).get("CID", [])
                break
        except Exception:
            pass
        time.sleep(2 * (attempt + 1))
    out: list[dict] = []
    for i in range(0, len(cids), 50):
        chunk = ",".join(str(c) for c in cids[i : i + 50])
        try:
            pr = requests.get(
                f"{_PUBCHEM}/compound/cid/{chunk}/property/IsomericSMILES,Title/JSON",
                headers=_UA, timeout=40, verify=_VERIFY,
            )
            if pr.status_code == 200:
                for p in pr.json().get("PropertyTable", {}).get("Properties", []):
                    s = p.get("IsomericSMILES")
                    if s:
                        out.append({"cid": p.get("CID"), "name": p.get("Title") or str(p.get("CID")), "smiles": s})
        except Exception:
            continue
    return out


def similar_compounds(smiles: str, cid: int | None = None, threshold: int = 70, max_records: int = 50) -> list[dict]:
    """Live 2-D similarity search → [{cid?, name, smiles}]. Merges ChEMBL + PubChem."""
    res = list(_chembl_similar(smiles, threshold, max_records))
    if cid:
        res += _pubchem_similar(cid, max(threshold, 90), max_records)
    # dedup by raw SMILES string (final canonical dedup happens after standardisation)
    seen, uniq = set(), []
    for r in res:
        if r["smiles"] not in seen:
            seen.add(r["smiles"])
            uniq.append(r)
    return uniq


def _profile(smiles: str) -> dict | None:
    std = standardize(smiles)
    if not std.ok:
        return None
    d = desc_mod.compute(std.parent_smiles)
    if d is None:
        return None
    a = admet_mod.score(d)
    return {
        "parent_smiles": std.parent_smiles,
        "inchikey": std.inchikey,
        "mw": d.mw, "logp": d.logp, "tpsa": d.tpsa, "qed": d.qed,
        "esol_logS": a.esol_logS, "pct_absorption": a.pct_absorption,
        "decision": a.decision,
    }


def _resolve_active(active: str):
    cand = resolve_one({"name": active})  # try as a name first
    if not cand.smiles and Chem.MolFromSmiles(active) is not None:
        cand = resolve_one({"name": active, "smiles": active})  # it was a SMILES
    return cand


def optimize_delivery(
    active: str,
    *,
    threshold: int = 60,
    max_records: int = 60,
    min_similarity: float = 0.35,
    top: int = 12,
) -> dict:
    cand = _resolve_active(active)
    if not cand.smiles:
        return {"error": f"could not resolve active '{active}'"}
    parent = _profile(cand.smiles)
    if parent is None:
        return {"error": "parent standardisation failed"}
    pfp = _morgan(parent["parent_smiles"])

    def _key(p):  # InChIKey connectivity block collapses stereo/charge variants
        return (p.get("inchikey") or p["parent_smiles"])[:14]

    analogs = []
    seen = {_key(parent)}  # exclude the parent & its stereo/charge variants
    for a in similar_compounds(parent["parent_smiles"], cid=cand.cid, threshold=threshold, max_records=max_records):
        prof = _profile(a["smiles"])
        if prof is None or _key(prof) in seen:
            continue
        seen.add(_key(prof))
        afp = _morgan(prof["parent_smiles"])
        if afp is None or pfp is None:
            continue
        tan = round(float(DataStructs.TanimotoSimilarity(pfp, afp)), 3)
        if tan < min_similarity or tan >= 0.999:  # drop the parent itself & distant hits
            continue
        d_abs = round(prof["pct_absorption"] - parent["pct_absorption"], 1)
        d_logS = round(prof["esol_logS"] - parent["esol_logS"], 2)
        gain = round(d_abs + 15 * d_logS, 1)  # blend; +1 logS ~ 10x solubility
        analogs.append({
            "cid": a["cid"], "name": a["name"], "similarity": tan,
            "pct_absorption": prof["pct_absorption"], "d_absorption": d_abs,
            "esol_logS": prof["esol_logS"], "d_logS": d_logS,
            "qed": prof["qed"], "delivery_gain": gain,
            "balanced_improvement": d_abs > 0 and d_logS > 0,
        })

    analogs.sort(key=lambda x: x["delivery_gain"], reverse=True)
    return {
        "workflow": "7 · Lead optimisation for delivery (known-actives analoging)",
        "active": {"name": cand.name, "source": cand.provenance, **parent},
        "similarity": "Morgan r=2, 2048-bit Tanimoto",
        "honesty": {
            "analogs": "real PubChem compounds, not generated",
            "delivery": "ESOL/TPSA estimates (workflow #1), not measured",
            "activity_retention": "inferred from structural similarity, NOT measured",
            "free_energy": "MM-GB/PBSA and learned physchem (KERMT/MegaMolBART) are the upgrade",
        },
        "analogs_considered": len(analogs),
        "ranked_analogs": analogs[:top],
    }


def _main(argv=None) -> int:
    import argparse, json, sys
    p = argparse.ArgumentParser(description="Anantham workflow #7 — delivery lead-opt")
    p.add_argument("--active", required=True, help="known active name or SMILES")
    p.add_argument("--threshold", type=int, default=60)
    p.add_argument("--max-records", type=int, default=60)
    p.add_argument("--top", type=int, default=12)
    p.add_argument("--out")
    args = p.parse_args(argv if argv is not None else sys.argv[1:])
    res = optimize_delivery(args.active, threshold=args.threshold, max_records=args.max_records, top=args.top)
    out = json.dumps(res, indent=2)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        open(args.out, "w").write(out)
        if "error" in res:
            print("error:", res["error"]); return 1
        print(f"wrote {args.out}  ·  active {res['active']['name']}  (%abs {res['active']['pct_absorption']}, logS {res['active']['esol_logS']})")
        print(f"  considered {res['analogs_considered']} analogs; top delivery-gain:")
        for a in res["ranked_analogs"][:6]:
            print(f"  gain {a['delivery_gain']:>6}  sim {a['similarity']}  %abs {a['pct_absorption']:>5} (Δ{a['d_absorption']:+})  logS {a['esol_logS']} (Δ{a['d_logS']:+})  {a['name'][:34]}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
