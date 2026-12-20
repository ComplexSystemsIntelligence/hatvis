> Degree assortativity of a hypergraph (after Chodrow 2020). For every hyperedge a pair of distinct member vertices is chosen — "uniform": all pairs (or n_samples random pairs), "top-bottom": the vertices of largest and smallest…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.metrics.degree_assortativity.html

# hatvis.metrics.degree_assortativity

hatvis.metrics.degree_assortativity(*H*, *kind='uniform'*, *random_state=None*, *n_samples=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/metrics.html#degree_assortativity)

Degree assortativity of a hypergraph (after Chodrow 2020).

For every hyperedge a pair of distinct member vertices is chosen — `"uniform"`: all pairs (or `n_samples` random pairs), `"top-bottom"`: the vertices of largest and smallest degree — and the Pearson correlation of their degrees is returned. Positive values: high-degree vertices share hyperedges with high-degree vertices.

## Examples using `hatvis.metrics.degree_assortativity`

!

[Null models: what is structure and what is chance?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/08_higher_order/plot_30_null_models.html)

Null models: what is structure and what is chance?
