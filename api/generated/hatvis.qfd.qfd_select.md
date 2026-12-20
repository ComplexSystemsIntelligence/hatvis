> Choose the development parameters by mixed-integer linear programming (Abonyi and Czvetkó 2022). Binary u_k=1 if parameter k is developed.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.qfd_select.html

# hatvis.qfd.qfd_select

hatvis.qfd.qfd_select(*relationship*, *costs=None*, *correlation=None*, *requirement=None*, *budget=None*, *max_actions=None*, *objective='max_satisfaction'*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/qfd.html#qfd_select)

Choose the development parameters by mixed-integer linear programming (Abonyi and Czvetkó 2022).

Binary $u_k=1$ if parameter $k$ is developed. The correlation roof spreads the effect: $\tilde u_l=\sum_k c_{lk}u_k$ (with $c_{kk}=1$), and the satisfaction of requirement $i$ is $y_i=\sum_l a_{il}\tilde u_l$.

- `objective="max_satisfaction"`: $\max\sum_i y_i$ subject to the budget $\sum_k c_k u_k\le C$, at most `max_actions` parameters and $y_i\ge\lambda_i$ (`requirement`, optional);

- `objective="min_cost"`: $\min\sum_k c_k u_k$ subject to $y_i\ge\lambda_i$.

Returns a table with the decision, cost and the contribution of every parameter; `.attrs` holds the total satisfaction, total cost and the satisfaction vector.

## Examples using `hatvis.qfd.qfd_select`

!

[QFD: which specifications should be developed?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_34_qfd_optimization.html)

QFD: which specifications should be developed?
