"""
Structure-based docking — workflow #2 (NEK2 prototype) and the reusable engine
behind #3 / #6.

Real AutoDock Vina docking: a protein target's ATP/active-site pocket, a receptor
prepared from a crystal structure, and 3D-embedded natural-product ligands from
workflow #1. Scores are **predictions** labelled `docking:AutoDock-Vina`, never
presented as measured binding; binding free energy (MM-GB/PBSA) is a further step,
not faked here.
"""

__all__ = ["targets", "prepare", "vina_dock", "screen"]
