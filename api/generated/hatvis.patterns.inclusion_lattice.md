> Hasse diagram of the inclusion order of a family of sets. sets is a hypergraph (its hyperedges) or a sequence of sets (e.g. the itemset column of a frequent-itemset table).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.patterns.inclusion_lattice.html

# hatvis.patterns.inclusion_lattice

hatvis.patterns.inclusion_lattice(*sets*, *labels=None*, *weights=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/patterns.html#inclusion_lattice)

Hasse diagram of the inclusion order of a family of sets.

`sets` is a hypergraph (its hyperedges) or a sequence of sets (e.g. the `itemset` column of a frequent-itemset table). Arcs point from a set to its covers (minimal proper supersets). Node attributes: `members`, `size`, `weight` and `level` (= size).

## Examples using `hatvis.patterns.inclusion_lattice`

!

[Frequent itemsets as a hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/07_patterns/plot_25_itemset_hypergraph.html)

Frequent itemsets as a hypergraph
