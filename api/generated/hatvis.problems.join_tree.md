> Join tree of an α-acyclic hypergraph. A maximum-weight spanning tree of the intersection graph (weights |ecap f|) is a join tree iff the hypergraph is α-acyclic (Bernstein and Goodman 1981;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.join_tree.html

# hatvis.problems.join_tree

hatvis.problems.join_tree(*H*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/problems.html#join_tree)

Join tree of an $\alpha$-acyclic hypergraph.

A maximum-weight spanning tree of the intersection graph (weights $|e\cap f|$) is a join tree iff the hypergraph is $\alpha$-acyclic (Bernstein and Goodman 1981; Maier 1983): for every vertex, the hyperedges containing it form a connected subtree (running intersection property). Raises `ValueError` if the hypergraph is not acyclic.

## Examples using `hatvis.problems.join_tree`

!

[Acyclic hypergraphs and join trees](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_32_acyclicity.html)

Acyclic hypergraphs and join trees
