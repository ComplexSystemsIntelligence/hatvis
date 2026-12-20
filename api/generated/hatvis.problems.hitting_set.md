> Minimum (cost) hitting set, i.e. minimum vertex cover / transversal, as an integer program. minΣ_i c_i y_i subject to Σ_i∈ ey_i≥1 for every non-empty hyperedge.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.hitting_set.html

# hatvis.problems.hitting_set

hatvis.problems.hitting_set(*H*, *costs=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/problems.html#hitting_set)

Minimum (cost) hitting set, i.e. minimum vertex cover / transversal, as an integer program.

$\min\sum_i c_i y_i$ subject to $\sum_{i\in e}y_i\ge1$ for every non-empty hyperedge.

## Examples using `hatvis.problems.hitting_set`

!

[Covering and hitting: minimal monitoring sets](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_31_sensor_placement.html)

Covering and hitting: minimal monitoring sets
