> GYO reduction (Graham 1979; Yu and Özsoyoğlu 1979). Repeatedly (a) deletes vertices that belong to exactly one hyperedge and (b) deletes hyperedges contained in another hyperedge (or empty).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.gyo_reduction.html

# hatvis.problems.gyo_reduction

hatvis.problems.gyo_reduction(*H*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/problems.html#gyo_reduction)

GYO reduction (Graham 1979; Yu and Özsoyoğlu 1979).

Repeatedly (a) deletes vertices that belong to exactly one hyperedge and (b) deletes hyperedges contained in another hyperedge (or empty). The hypergraph is $\alpha$-acyclic iff the reduction ends with at most one (possibly empty) hyperedge. Returns the verdict and the list of reduction steps `("vertex",v)` / `("edge",e)`.

## Examples using `hatvis.problems.gyo_reduction`

!

[Acyclic hypergraphs and join trees](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_32_acyclicity.html)

Acyclic hypergraphs and join trees
