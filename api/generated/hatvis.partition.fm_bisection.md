> Balanced bisection minimizing the cut-net metric (Fiduccia and Mattheyses 1982). Each start draws a random balanced bisection and applies FM passes until no pass improves the cut; the best of n_starts runs is returned.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.fm_bisection.html

# hatvis.partition.fm_bisection

hatvis.partition.fm_bisection(*H*, *imbalance=0.05*, *n_starts=10*, *max_passes=20*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/partition.html#fm_bisection)

Balanced bisection minimizing the cut-net metric (Fiduccia and Mattheyses 1982).

Each start draws a random balanced bisection and applies FM passes until no pass improves the cut; the best of `n_starts` runs is returned. A block may hold at most $(1+\varepsilon)\lceil n/2\rceil$ vertices.

## Examples using `hatvis.partition.fm_bisection`

!

[Balanced partitioning and normalized cuts](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_23_partitioning.html)

Balanced partitioning and normalized cuts
