> Combinatorial problems formulated on hypergraphs. Many decision problems are naturally stated on a family of sets: set cover – choose hyperedges that cover all vertices at minimum cost (staffing, sensor placement, test selection);

Source: https://complexsystemsintelligence.github.io/hatvis/api/problems.html

# `hatvis.problems`

Combinatorial problems formulated on hypergraphs.

Many decision problems are naturally stated on a family of sets:

- **set cover** – choose hyperedges that cover all vertices at minimum cost (staffing, sensor placement, test selection);

- **hitting set / transversal** – choose vertices that meet every hyperedge (minimal diagnoses, key resources, monitoring points); the minimal transversals form the *transversal hypergraph*$Tr(H)$;

- **matching** and **independent sets** – non-conflicting selections;

- **coloring** – conflict-free scheduling (no hyperedge monochromatic);

- **acyclicity** – GYO reduction and join trees (relational databases, efficient inference);

- **directed hypergraphs** – B-reachability and shortest hyperpaths for AND-type dependencies (assembly, Horn clauses, reaction networks).

Set cover, hitting set, minimal transversals, matching, coloring, acyclicity and join trees, conformality, Helly property, directed hyperpaths.

## Functions

| [`greedy_set_cover`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.greedy_set_cover.html#hatvis.problems.greedy_set_cover)(H[, universe, costs]) | Greedy set cover (Chvátal 1979). |
|---|---|
| [`set_cover`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.set_cover.html#hatvis.problems.set_cover)(H[, universe, costs]) | Minimum-cost set cover as an integer program (solved with SciPy's HiGHS interface). |
| [`greedy_hitting_set`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.greedy_hitting_set.html#hatvis.problems.greedy_hitting_set)(H[, costs]) | Greedy hitting set: the greedy set cover of the dual hypergraph. |
| [`hitting_set`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.hitting_set.html#hatvis.problems.hitting_set)(H[, costs]) | Minimum (cost) hitting set, i.e. minimum vertex cover / transversal, as an integer program. |
| [`minimal_transversals`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.minimal_transversals.html#hatvis.problems.minimal_transversals)(H[, max_size]) | All minimal transversals (Berge's sequential algorithm). |
| [`transversal_hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.transversal_hypergraph.html#hatvis.problems.transversal_hypergraph)(H[, max_size]) | The transversal (blocker) hypergraph $Tr(H)$ of the minimal transversals. |
| [`maximum_matching`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.maximum_matching.html#hatvis.problems.maximum_matching)(H[, weighted]) | Maximum (weight) matching: pairwise disjoint hyperedges, as an integer program. |
| [`greedy_coloring`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.greedy_coloring.html#hatvis.problems.greedy_coloring)(H[, strong, order]) | Greedy vertex coloring. |
| [`is_two_colorable`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.is_two_colorable.html#hatvis.problems.is_two_colorable)(H[, max_nodes]) | Decide Property B (2-colorability without monochromatic hyperedge) by backtracking. |
| [`gyo_reduction`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.gyo_reduction.html#hatvis.problems.gyo_reduction)(H) | GYO reduction (Graham 1979; Yu and Özsoyoğlu 1979). |
| [`is_alpha_acyclic`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.is_alpha_acyclic.html#hatvis.problems.is_alpha_acyclic)(H) | True if the hypergraph is $\alpha$-acyclic (see [`gyo_reduction()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.gyo_reduction.html#hatvis.problems.gyo_reduction)). |
| [`join_tree`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.join_tree.html#hatvis.problems.join_tree)(H) | Join tree of an $\alpha$-acyclic hypergraph. |
| [`is_conformal`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.is_conformal.html#hatvis.problems.is_conformal)(H) | Conformality: every maximal clique of the clique expansion lies inside a hyperedge. |
| [`has_helly_property`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.has_helly_property.html#hatvis.problems.has_helly_property)(H) | Helly property: every pairwise intersecting subfamily has a common vertex. |
| [`b_reachable`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.b_reachable.html#hatvis.problems.b_reachable)(D, sources) | Vertices B-reachable from `sources` (B-visit, Gallo et al. 1993). |
| [`shortest_hyperpaths`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.shortest_hyperpaths.html#hatvis.problems.shortest_hyperpaths)(D, sources[, cost]) | Minimum B-hyperpath distances from `sources` (SBT procedure of Gallo et al. 1993). |
