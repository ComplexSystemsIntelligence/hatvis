> Normalized propagation operator of the hypergraph. Theta=D_v^-1/2BWD_e^-1B^mathsfTD_v^-1/2. With self_loops=True every vertex gets an extra singleton hyperedge of weight 1, as is customary in HGNN implementations.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.propagation_operator.html

# hatvis.learning.propagation_operator

hatvis.learning.propagation_operator(*H*, *self_loops=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/learning.html#propagation_operator)

Normalized propagation operator of the hypergraph.

$\boldsymbol{\Theta}=\mathbf{D}_v^{-1/2}\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}\mathbf{D}_v^{-1/2}$.

With `self_loops=True` every vertex gets an extra singleton hyperedge of weight 1, as is customary in HGNN implementations.
