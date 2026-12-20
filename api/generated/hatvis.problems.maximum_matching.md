> Maximum (weight) matching: pairwise disjoint hyperedges, as an integer program. maxΣ_e w_e x_e subject to Σ_eni ix_e≤1 for every vertex.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.maximum_matching.html

# hatvis.problems.maximum_matching

hatvis.problems.maximum_matching(*H*, *weighted=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/problems.html#maximum_matching)

Maximum (weight) matching: pairwise disjoint hyperedges, as an integer program.

$\max\sum_e w_e x_e$ subject to $\sum_{e\ni i}x_e\le1$ for every vertex.
