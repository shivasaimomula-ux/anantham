"""
Candidate-library resolver — the plant/compound-name → machine-readable SMILES bridge
(workflow #1, "Candidate Library" node).

The protocol names COCONUT / NPASS / LOTUS as the natural-product provenance layer.
LOTUS is already integrated on the app side (src/lib/server/sources/lotus.ts); this
service-side resolver covers the compute path:

  * an explicit {name, smiles} active is used as given (provenance: "catalogue");
  * a bare name is resolved to a real structure via PubChem PUG REST
    (provenance: "pubchem") — a public-domain, deterministic lookup.

Each record carries its provenance so nothing is presented as more authoritative than
it is. A name that cannot be resolved returns smiles=None with a reason (never guessed).
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import requests

_CA = "/root/.ccr/ca-bundle.crt"
_VERIFY = _CA if os.path.exists(_CA) else True
_PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
_UA = {"User-Agent": "Anantham/1.0 (open medicinal-plant informatics)"}


@dataclass
class Candidate:
    name: str
    smiles: str | None
    provenance: str  # "catalogue" | "pubchem" | "unresolved"
    cid: int | None = None
    reason: str | None = None


def _pubchem_smiles(name: str) -> tuple[str | None, int | None]:
    for prop in ("IsomericSMILES", "CanonicalSMILES", "SMILES"):
        url = f"{_PUBCHEM}/compound/name/{requests.utils.quote(name)}/property/{prop}/JSON"
        try:
            r = requests.get(url, headers=_UA, timeout=20, verify=_VERIFY)
            if r.status_code != 200:
                continue
            props = r.json().get("PropertyTable", {}).get("Properties", [])
            if props and props[0].get(prop):
                return props[0][prop], props[0].get("CID")
        except Exception:
            continue
    return None, None


def resolve_one(item: dict) -> Candidate:
    name = (item.get("name") or "").strip() or "(unnamed)"
    smiles = (item.get("smiles") or "").strip()
    if smiles:
        return Candidate(name=name, smiles=smiles, provenance="catalogue")
    s, cid = _pubchem_smiles(name)
    if s:
        return Candidate(name=name, smiles=s, provenance="pubchem", cid=cid)
    return Candidate(name=name, smiles=None, provenance="unresolved", reason="no structure found")


def resolve(actives: list[dict]) -> list[Candidate]:
    """Resolve a list of {name, smiles?} actives into structures with provenance."""
    return [resolve_one(a) for a in actives]
