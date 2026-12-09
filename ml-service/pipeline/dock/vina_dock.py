"""
AutoDock Vina docking wrapper — the "Docking" node of workflow #2.

Thin, reproducible wrapper around the Vina Python bindings (fixed seed). Returns the
best affinity and all pose energies in kcal/mol, labelled as a docking PREDICTION.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from vina import Vina

SEED = 42
VINA_VERSION = "AutoDock-Vina (vina 1.2.7)"


@dataclass
class DockResult:
    ok: bool
    best_affinity: float | None = None  # kcal/mol (most negative = strongest predicted)
    modes: list[float] = field(default_factory=list)
    method: str = f"docking:{VINA_VERSION}"
    label: str = "predicted binding affinity — NOT a measured Kd/IC50"
    reason: str | None = None


@dataclass
class RescoreResult:
    ok: bool
    vina: float | None = None  # Vina score of the top Vina pose (kcal/mol)
    vinardo: float | None = None  # Vinardo rescore of that SAME pose (kcal/mol)
    vina_modes: list[float] = field(default_factory=list)
    method: str = "docking:Vina + rescore:Vinardo (both predicted)"
    reason: str | None = None


def dock(
    receptor_pdbqt: str,
    ligand_pdbqt: str,
    center: list[float],
    size: list[float],
    exhaustiveness: int = 8,
    n_poses: int = 9,
) -> DockResult:
    try:
        v = Vina(sf_name="vina", seed=SEED, verbosity=0)
        v.set_receptor(receptor_pdbqt)
        v.set_ligand_from_file(ligand_pdbqt)
        v.compute_vina_maps(center=center, box_size=size)
        v.dock(exhaustiveness=exhaustiveness, n_poses=n_poses)
        energies = v.energies(n_poses=n_poses)
        modes = [round(float(r[0]), 2) for r in energies]
        return DockResult(ok=True, best_affinity=modes[0] if modes else None, modes=modes)
    except Exception as e:  # pragma: no cover
        return DockResult(ok=False, reason=f"docking failed: {e}")


def dock_rescore(
    receptor_pdbqt: str,
    ligand_pdbqt: str,
    center: list[float],
    size: list[float],
    exhaustiveness: int = 8,
    n_poses: int = 9,
) -> RescoreResult:
    """Dock with Vina, then rescore the top Vina pose with the Vinardo scoring function
    (workflow #5). Two scoring functions, one pose — an honest consensus and spread."""
    try:
        v = Vina(sf_name="vina", seed=SEED, verbosity=0)
        v.set_receptor(receptor_pdbqt)
        v.set_ligand_from_file(ligand_pdbqt)
        v.compute_vina_maps(center=center, box_size=size)
        v.dock(exhaustiveness=exhaustiveness, n_poses=n_poses)
        modes = [round(float(r[0]), 2) for r in v.energies(n_poses=n_poses)]

        pose = ligand_pdbqt.replace(".pdbqt", "_pose.pdbqt")
        v.write_poses(pose, n_poses=1, overwrite=True)
        single = ligand_pdbqt.replace(".pdbqt", "_pose1.pdbqt")
        with open(pose) as f, open(single, "w") as o:
            for ln in f:
                if not ln.startswith(("MODEL", "ENDMDL")):
                    o.write(ln)

        vd = Vina(sf_name="vinardo", seed=SEED, verbosity=0)
        vd.set_receptor(receptor_pdbqt)
        vd.compute_vina_maps(center=center, box_size=size)
        vd.set_ligand_from_file(single)
        vinardo = round(float(vd.score()[0]), 2)
        return RescoreResult(ok=True, vina=modes[0] if modes else None, vinardo=vinardo, vina_modes=modes)
    except Exception as e:  # pragma: no cover
        return RescoreResult(ok=False, reason=f"dock/rescore failed: {e}")
