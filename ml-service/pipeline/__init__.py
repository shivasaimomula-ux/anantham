"""
Anantham discovery pipeline — workflow modules built per the
Anantham Workflow Development Protocol (Claude-assisted build order).

Critical path: #1 Compound Library + ADMET  →  #2 NEK2 prototype  →
#3 Small-Molecule Virtual Screening  →  (#4, #5, #6)  →  (#7, #8)  →  phase-two.

Honesty contract (carried from the product's standing rules):
  * RDKit physicochemistry and druglikeness are EXACT computations — not estimates.
  * Anything predicted by a literature equation (ESOL logS, TPSA %ABS) is labelled
    `method: "estimate:<name>"`, never presented as measured.
  * Anything awaiting a trained model is labelled `method: "heuristic"` / `unscored`.
  * Nothing is fabricated; a value we cannot compute is returned as null with a reason.
"""

__all__ = ["standardize", "descriptors", "admet", "resolve", "library"]
