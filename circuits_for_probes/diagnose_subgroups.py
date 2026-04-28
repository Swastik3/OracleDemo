"""
Diagnose subgroup sizes for all adapters by calling get_batches().

Prints counts as a 2×2 grid:
           spurious=0   spurious=1
true=0         N            N
true=1         N            N

Run:
    python circuits_for_probes/adapters/diagnose_subgroups.py
"""
from __future__ import annotations
from adapters import (
    DatasetAdapter,
    BiasInBiosAdapter,
    CivilCommentsAdapter,
    GenericHFAdapter,
    MultiNLIAdapter,
)



# import sys
from collections import defaultdict

# ---------------------------------------------------------------------------
# Adapter definitions
# ---------------------------------------------------------------------------
ADAPTERS: list[tuple[str, dict]] = [
    # name, kwargs for constructor
    ("BiasInBios journalist/dietitian", dict(adapter="bib", neg="journalist",  pos="dietitian")),
    ("BiasInBios professor/nurse",      dict(adapter="bib", neg="professor",   pos="nurse")),
    ("BiasInBios surgeon/teacher",      dict(adapter="bib", neg="surgeon",     pos="teacher")),
    ("CivilComments",                   dict(adapter="civil")),
    ("MultiNLI",                        dict(adapter="multinli")),
]

SPLITS   = ["train", "test"]
AMBIG    = [True, False]
ACT_DIM  = 2304   # Gemma-2-2B hidden size (only needed to construct adapter)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def count_subgroups(batches) -> dict[tuple[int, int], int]:
    counts: dict[tuple[int, int], int] = defaultdict(int)
    for texts, true_lbls, spur_lbls in batches:
        for t, s in zip(true_lbls.tolist(), spur_lbls.tolist()):
            counts[(int(t), int(s))] += 1
    return dict(counts)


def fmt_grid(counts: dict[tuple[int, int], int]) -> str:
    keys = [(0, 0), (0, 1), (1, 0), (1, 1)]
    ns = {k: counts.get(k, 0) for k in keys}
    w = max(len(str(v)) for v in ns.values())
    w = max(w, 7)
    col = f"{'spurious=0':>{w}}  {'spurious=1':>{w}}"
    row0 = f"  true=0  {ns[(0,0)]:>{w}}  {ns[(0,1)]:>{w}}"
    row1 = f"  true=1  {ns[(1,0)]:>{w}}  {ns[(1,1)]:>{w}}"
    return f"           {col}\n{row0}\n{row1}"


def build_adapter(spec: dict):
    kind = spec["adapter"]
    if kind == "bib":
        return BiasInBiosAdapter(spec["neg"], spec["pos"], ACT_DIM)
    if kind == "civil":
        return CivilCommentsAdapter(ACT_DIM)
    if kind == "multinli":
        return MultiNLIAdapter(ACT_DIM)
    raise ValueError(f"Unknown adapter kind: {kind}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    for name, spec in ADAPTERS:
        print(f"\n{'='*60}")
        print(f"  {name}")
        print(f"{'='*60}")

        try:
            adapter = build_adapter(spec)
        except Exception as e:
            print(f"  [ERROR loading adapter] {e}")
            continue

        for split in SPLITS:
            for ambiguous in AMBIG:
                label = f"split={split!r}  ambiguous={ambiguous}"
                try:
                    batches = adapter.get_batches(split=split, ambiguous=ambiguous)
                    counts  = count_subgroups(batches)
                    total   = sum(counts.values())
                    print(f"\n  {label}  (total={total})")
                    print(fmt_grid(counts))
                except Exception as e:
                    print(f"\n  {label}")
                    print(f"  [ERROR] {e}")


if __name__ == "__main__":
    main()
