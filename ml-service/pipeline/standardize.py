"""
Structure standardisation + protonation — the first step of workflow #1.

Turns a raw/ambiguous SMILES (from a natural-product DB or a name lookup) into a
clean, canonical neutral parent AND a physiological (pH 7.4) protonation state.

All operations are RDKit `rdMolStandardize` + dimorphite-dl — deterministic chemistry,
not estimation. A molecule that cannot be parsed returns `ok=False` with the reason;
it is never silently dropped or guessed.
"""
from __future__ import annotations

from dataclasses import dataclass

from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

try:
    from dimorphite_dl import protonate_smiles

    _DIMORPHITE = True
except Exception:  # pragma: no cover
    _DIMORPHITE = False

# Physiological pH used for the downstream (docking-ready) protonation state.
PH = 7.4

_normalizer = rdMolStandardize.Normalizer()
_uncharger = rdMolStandardize.Uncharger()
_largest = rdMolStandardize.LargestFragmentChooser()


@dataclass
class Standardized:
    ok: bool
    input_smiles: str
    parent_smiles: str | None = None  # clean neutral parent (for descriptors)
    protonated_smiles: str | None = None  # dominant microspecies at pH 7.4 (for docking)
    inchikey: str | None = None
    reason: str | None = None  # why ok is False
    protonation_method: str | None = None


def standardize(smiles: str) -> Standardized:
    """Clean → largest fragment → normalise → uncharge → canonicalise, then protonate."""
    s = (smiles or "").strip()
    if not s:
        return Standardized(ok=False, input_smiles=smiles, reason="empty SMILES")

    mol = Chem.MolFromSmiles(s)
    if mol is None:
        return Standardized(ok=False, input_smiles=smiles, reason="unparseable SMILES")

    try:
        mol = rdMolStandardize.Cleanup(mol)
        mol = _largest.choose(mol)  # strip salts / counter-ions → the active itself
        mol = _normalizer.normalize(mol)
        neutral = _uncharger.uncharge(mol)  # neutral parent for Ro5/QED-style descriptors
    except Exception as e:  # pragma: no cover
        return Standardized(ok=False, input_smiles=smiles, reason=f"standardisation error: {e}")

    parent = Chem.MolToSmiles(neutral)
    inchikey = Chem.MolToInchiKey(neutral) or None

    # Physiological protonation state for the docking-ready structure.
    protonated = parent
    method = "neutral-parent (dimorphite-dl unavailable)"
    if _DIMORPHITE:
        try:
            states = protonate_smiles(parent, ph_min=PH, ph_max=PH)
            if states:
                protonated = states[0]
                method = f"dimorphite-dl @ pH {PH}"
        except Exception:
            method = "neutral-parent (protonation failed)"

    return Standardized(
        ok=True,
        input_smiles=smiles,
        parent_smiles=parent,
        protonated_smiles=protonated,
        inchikey=inchikey,
        protonation_method=method,
    )
