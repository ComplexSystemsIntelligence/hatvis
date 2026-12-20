> Quality of a vertex partition. cut (cut-net): total weight of hyperedges that touch more than one block; km1 (connectivity − 1): Σ_e w_e(λ_e-1), where λ_e is the number of blocks touched by e;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.cut_metrics.html

# hatvis.partition.cut_metrics

hatvis.partition.cut_metrics(*H*, *partition*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/partition.html#cut_metrics)

Quality of a vertex partition.

- `cut` (cut-net): total weight of hyperedges that touch more than one block;

- `km1` (connectivity − 1): $\sum_e w_e(\lambda_e-1)$, where $\lambda_e$ is the number of blocks touched by $e$;

- `soed`: sum of external degrees, $\sum_{e\,\mathrm{cut}} w_e\lambda_e$;

- `imbalance`: largest block size divided by the ideal size, minus one.

## Examples using `hatvis.partition.cut_metrics`

!

[Balanced partitioning and normalized cuts](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_23_partitioning.html)

Balanced partitioning and normalized cuts
