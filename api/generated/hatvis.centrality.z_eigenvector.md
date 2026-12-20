> Z-eigenvector centrality (ZEC) of a uniform hypergraph (Benson 2019). Solves Ax^k-1=lambdax, |x|_1=1, x>0 with the shifted symmetric higher-order power method (Kolda and Mayo 2011), xleftarrow(Ax^k-1+alphax)/|·|_1.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.z_eigenvector.html

# hatvis.centrality.z_eigenvector

hatvis.centrality.z_eigenvector(*H*, *alpha=1.0*, *tol=1e-10*, *max_iter=5000*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/centrality.html#z_eigenvector)

Z-eigenvector centrality (ZEC) of a uniform hypergraph (Benson 2019).

Solves $\mathcal{A}\mathbf{x}^{k-1}=\lambda\mathbf{x}$, $\|\mathbf{x}\|_1=1$, $\mathbf{x}>0$ with the shifted symmetric higher-order power method (Kolda and Mayo 2011), $\mathbf{x}\leftarrow(\mathcal{A}\mathbf{x}^{k-1}+\alpha\mathbf{x})/\|\cdot\|_1$. Z-eigenvectors need not be unique; the iteration starts from the uniform vector.
