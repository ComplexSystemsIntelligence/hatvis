> Hypergraph stochastic block model with planted communities. Vertices are split into n_communities equal groups. Each of the m hyperedges draws its size uniformly from sizes;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.models.planted_partition.html

# hatvis.models.planted_partition

hatvis.models.planted_partition(*n*, *n_communities*, *m*, *sizes=(2,3,4)*, *p_in=0.8*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/models.html#planted_partition)

Hypergraph stochastic block model with planted communities.

Vertices are split into `n_communities` equal groups. Each of the `m` hyperedges draws its size uniformly from `sizes`; with probability `p_in` all its vertices come from one random community, otherwise from the whole vertex set. Returns the hypergraph and the ground-truth labels.

## Examples using `hatvis.models.planted_partition`

!

[Community detection on a planted-partition hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_21_planted_communities.html)

Community detection on a planted-partition hypergraph

!

[Balanced partitioning and normalized cuts](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_23_partitioning.html)

Balanced partitioning and normalized cuts

!

[Diffusion and group consensus](https://complexsystemsintelligence.github.io/hatvis/auto_examples/10_dynamics_learning/plot_35_diffusion_consensus.html)

Diffusion and group consensus

!

[Semi-supervised learning and hyperedge prediction](https://complexsystemsintelligence.github.io/hatvis/auto_examples/10_dynamics_learning/plot_37_learning.html)

Semi-supervised learning and hyperedge prediction
