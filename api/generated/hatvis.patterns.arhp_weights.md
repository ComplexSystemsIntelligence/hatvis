> Hyperedge weights of association-rule hypergraph partitioning (Han et al. 1997). The weight of a frequent itemset X is the mean confidence of the rules Xsetminus{i}Rightarrow{i}, i∈ X;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.patterns.arhp_weights.html

# hatvis.patterns.arhp_weights

hatvis.patterns.arhp_weights(*itemsets*, *min_size=2*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/patterns.html#arhp_weights)

Hyperedge weights of association-rule hypergraph partitioning (Han et al. 1997).

The weight of a frequent itemset $X$ is the mean confidence of the rules $X\setminus\{i\}\Rightarrow\{i\}$, $i\in X$; clustering the resulting weighted itemset hypergraph groups items that predict each other.

## Examples using `hatvis.patterns.arhp_weights`

!

[Association rules as a directed hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/07_patterns/plot_26_association_rules.html)

Association rules as a directed hypergraph
