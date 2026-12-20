> Minimum-cost set cover as an integer program (solved with SciPy’s HiGHS interface). minΣ_e c_e x_e subject to Σ_eni ix_e≥1 for every vertex i of the universe, x_e∈{0,1}.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.set_cover.html

# hatvis.problems.set_cover

hatvis.problems.set_cover(*H*, *universe=None*, *costs=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/problems.html#set_cover)

Minimum-cost set cover as an integer program (solved with SciPy’s HiGHS interface).

$\min\sum_e c_e x_e$ subject to $\sum_{e\ni i}x_e\ge1$ for every vertex $i$ of the universe, $x_e\in\{0,1\}$.

## Examples using `hatvis.problems.set_cover`

!

[Covering and hitting: minimal monitoring sets](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_31_sensor_placement.html)

Covering and hitting: minimal monitoring sets
