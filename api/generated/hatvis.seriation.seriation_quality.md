> Compactness of an ordered incidence matrix. moore stress – Σ_i,kbig[(x_ik-x_i+1,k)^2+(x_ik-x_i,k+1)^2big] on the 0/1 pattern (lower is better; Niermann 2005);

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.seriation.seriation_quality.html

# hatvis.seriation.seriation_quality

hatvis.seriation.seriation_quality(*H*, *rows=None*, *cols=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/seriation.html#seriation_quality)

Compactness of an ordered incidence matrix.

- `moorestress` – $\sum_{i,k}\big[(x_{ik}-x_{i+1,k})^2+(x_{ik}-x_{i,k+1})^2\big]$ on the 0/1 pattern (lower is better; Niermann 2005);

- `bondenergy` – $\sum_{i,k}x_{ik}(x_{i+1,k}+x_{i,k+1})$ (higher is better; McCormick, Schweitzer and White 1972).

## Examples using `hatvis.seriation.seriation_quality`

!

[Seriation of the incidence matrix](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_05_seriation.html)

Seriation of the incidence matrix
