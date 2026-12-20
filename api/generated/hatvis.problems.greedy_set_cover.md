> Greedy set cover (Chvátal 1979). Repeatedly picks the hyperedge with the smallest cost per newly covered vertex, c_e/|ecap U|, until the universe U (default: all non-isolated vertices) is covered.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.problems.greedy_set_cover.html

# hatvis.problems.greedy_set_cover

hatvis.problems.greedy_set_cover(*H*, *universe=None*, *costs=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/problems.html#greedy_set_cover)

Greedy set cover (Chvátal 1979).

Repeatedly picks the hyperedge with the smallest cost per newly covered vertex, $c_e/|e\cap U|$, until the universe $U$ (default: all non-isolated vertices) is covered. The result is within a factor $H_{\max|e|}\le 1+\ln\max|e|$ of the optimum.

## Examples using `hatvis.problems.greedy_set_cover`

!

[Covering and hitting: minimal monitoring sets](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_31_sensor_placement.html)

Covering and hitting: minimal monitoring sets
