> QFD as a minimum-cost flow (assignment) problem. A network source → parameters → requirements → sink is built: every parameter can serve at most one requirement (capacity 1, cost c_k), a parameter can be assigned only to a…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.qfd_min_cost_assignment.html

# hatvis.qfd.qfd_min_cost_assignment

hatvis.qfd.qfd_min_cost_assignment(*relationship*, *costs=None*, *demand=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/qfd.html#qfd_min_cost_assignment)

QFD as a minimum-cost flow (assignment) problem.

A network source $\to$ parameters $\to$ requirements $\to$ sink is built: every parameter can serve at most one requirement (capacity 1, cost $c_k$), a parameter can be assigned only to a requirement it influences, and requirement $i$ needs `demand[i]` parameters (default 1). The minimum-cost flow selects the cheapest parameters that satisfy all requirements — pairwise assignments only, which is why this model misses the group effects that the hypergraph view reveals (Abonyi and Czvetkó 2022).

## Examples using `hatvis.qfd.qfd_min_cost_assignment`

!

[QFD: which specifications should be developed?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_34_qfd_optimization.html)

QFD: which specifications should be developed?
