> Synthetic news articles described by their themes (a stand-in for GDELT-type data). Each article (hyperedge) mixes one or two narratives (theme groups) and some background themes;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.make_news_transactions.html

# hatvis.datasets.make_news_transactions

hatvis.datasets.make_news_transactions(*n_per_period=120*, *periods=('2021','2022','2023')*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/datasets.html#make_news_transactions)

Synthetic news articles described by their themes (a stand-in for GDELT-type data).

Each article (hyperedge) mixes one or two *narratives* (theme groups) and some background themes; the popularity of the narratives changes over the periods (e.g. finance and loss-and-damage grow, energy shifts), so frequent patterns, communities and their evolution can be studied. Returns a [`TemporalHypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.TemporalHypergraph.html#hatvis.core.TemporalHypergraph) with `edge_data["time"]` and the planted `narrative` of each article.

## Examples using `hatvis.datasets.make_news_transactions`

!

[PAOH: a dynamic hypergraph without clutter](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_07_paoh.html)

PAOH: a dynamic hypergraph without clutter

!

[UpSet view of frequent theme combinations](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_08_upset.html)

UpSet view of frequent theme combinations

!

[Co-clustering vertices and hyperedges](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_24_coclustering.html)

Co-clustering vertices and hyperedges

!

[Frequent itemsets as a hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/07_patterns/plot_25_itemset_hypergraph.html)

Frequent itemsets as a hypergraph

!

[Association rules as a directed hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/07_patterns/plot_26_association_rules.html)

Association rules as a directed hypergraph

!

[Simpliciality and nestedness: hypergraph or simplicial complex?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/08_higher_order/plot_29_simpliciality.html)

Simpliciality and nestedness: hypergraph or simplicial complex?

!

[Evolving narratives in a temporal hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/11_temporal/plot_38_evolving_narratives.html)

Evolving narratives in a temporal hypergraph
