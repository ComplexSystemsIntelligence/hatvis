> Balanced hypergraph partitioning. Partitioning splits the vertices into k blocks of (nearly) equal size while cutting as few hyperedges as possible.

Source: https://complexsystemsintelligence.github.io/hatvis/api/partition.html

# `hatvis.partition`

Balanced hypergraph partitioning.

Partitioning splits the vertices into $k$ blocks of (nearly) equal size while cutting as few hyperedges as possible. It is the classical model of VLSI netlist partitioning and of the formation of manufacturing cells, where a cut hyperedge is an activity whose resources are spread over several cells. The module implements the Fiduccia–Mattheyses (1982) move-based refinement, multi-start bisection and recursive bisection; for very large instances use dedicated tools such as hMETIS or KaHyPar.

Cut metrics, Fiduccia-Mattheyses bisection, recursive bisection, normalized cut.

## Functions

| [`cut_metrics`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.cut_metrics.html#hatvis.partition.cut_metrics)(H, partition) | Quality of a vertex partition. |
|---|---|
| [`normalized_cut`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.normalized_cut.html#hatvis.partition.normalized_cut)(H, subset) | Normalized hypergraph cut of a vertex set $S$ (Zhou et al. 2006). |
| [`fm_bisection`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.fm_bisection.html#hatvis.partition.fm_bisection)(H[, imbalance, n_starts, ...]) | Balanced bisection minimizing the cut-net metric (Fiduccia and Mattheyses 1982). |
| [`recursive_bisection`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.recursive_bisection.html#hatvis.partition.recursive_bisection)(H, n_blocks[, ...]) | $k$-way partition by recursive FM bisection (`n_blocks` a power of two is balanced best). |
