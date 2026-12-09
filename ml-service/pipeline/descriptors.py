"""
Physicochemistry + druglikeness — EXACT RDKit computations (workflow #1).

Every value here is computed directly from the structure (no model, no estimate),
so it is reported as `method: "computed:rdkit"`. Structural-alert catalogues
(PAINS, Brenk) are RDKit's bundled FilterCatalog — real substructure matches.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, QED
from rdkit.Chem import rdMolDescriptors as rd
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams

# Build the PAINS + Brenk alert catalogue once (expensive to construct).
_params = FilterCatalogParams()
_params.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS)
_params.AddCatalog(FilterCatalogParams.FilterCatalogs.BRENK)
_catalog = FilterCatalog(_params)


@dataclass
class Descriptors2D:
    mw: float
    logp: float  # Crippen
    hbd: int
    hba: int
    tpsa: float
    rotatable_bonds: int
    aromatic_rings: int
    fraction_csp3: float
    heavy_atoms: int
    rings: int
    qed: float
    molar_refractivity: float
    # druglikeness rule outcomes (True = passes the rule)
    lipinski_violations: int = 0
    passes_lipinski: bool = True
    passes_veber: bool = True
    passes_egan: bool = True
    # structural alerts (real substructure hits)
    alerts: list[str] = field(default_factory=list)
    method: str = "computed:rdkit"


def compute(parent_smiles: str) -> Descriptors2D | None:
    m = Chem.MolFromSmiles(parent_smiles)
    if m is None:
        return None

    mw = float(Descriptors.MolWt(m))
    logp = float(Crippen.MolLogP(m))
    hbd = int(rd.CalcNumHBD(m))
    hba = int(rd.CalcNumHBA(m))
    tpsa = float(rd.CalcTPSA(m))
    rot = int(rd.CalcNumRotatableBonds(m))
    arom = int(rd.CalcNumAromaticRings(m))
    fsp3 = float(rd.CalcFractionCSP3(m))
    mr = float(Crippen.MolMR(m))

    # Lipinski Ro5 (count of violations — NPs may legitimately break it; we report, not reject).
    lip = sum([mw > 500, logp > 5, hbd > 5, hba > 10])
    # Veber oral-bioavailability rule.
    veber = rot <= 10 and tpsa <= 140
    # Egan absorption ellipse (simplified bounds).
    egan = tpsa <= 131.6 and -1 <= logp <= 5.88

    alerts = []
    for entry in _catalog.GetMatches(m):
        alerts.append(entry.GetDescription())

    return Descriptors2D(
        mw=round(mw, 2),
        logp=round(logp, 2),
        hbd=hbd,
        hba=hba,
        tpsa=round(tpsa, 1),
        rotatable_bonds=rot,
        aromatic_rings=arom,
        fraction_csp3=round(fsp3, 3),
        heavy_atoms=m.GetNumHeavyAtoms(),
        rings=int(rd.CalcNumRings(m)),
        qed=round(float(QED.qed(m)), 3),
        molar_refractivity=round(mr, 2),
        lipinski_violations=int(lip),
        passes_lipinski=lip <= 1,
        passes_veber=bool(veber),
        passes_egan=bool(egan),
        alerts=sorted(set(alerts)),
    )
