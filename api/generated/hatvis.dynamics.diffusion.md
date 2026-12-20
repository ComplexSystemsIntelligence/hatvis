> Linear diffusion dotx=-Lx with a hypergraph Laplacian. kind="randomwalk" uses I-D_v^-1BWD_e^-1B^mathsfT (averaging dynamics: every vertex moves towards the mean of its hyperedges); "bolla" conserves the total mass.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.dynamics.diffusion.html

# hatvis.dynamics.diffusion

hatvis.dynamics.diffusion(*H*, *x0*, *times*, *kind='randomwalk'*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/dynamics.html#diffusion)

Linear diffusion $\dot{\mathbf{x}}=-\mathbf{L}\mathbf{x}$ with a hypergraph Laplacian.

`kind="randomwalk"` uses $\mathbf{I}-\mathbf{D}_v^{-1}\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}$ (averaging dynamics: every vertex moves towards the mean of its hyperedges); `"bolla"` conserves the total mass. Returns a `DataFrame` (time x vertices).

## Examples using `hatvis.dynamics.diffusion`

!

[Diffusion and group consensus](https://complexsystemsintelligence.github.io/hatvis/auto_examples/10_dynamics_learning/plot_35_diffusion_consensus.html)

Diffusion and group consensus
