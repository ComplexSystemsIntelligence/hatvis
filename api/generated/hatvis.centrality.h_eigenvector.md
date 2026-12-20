> H-eigenvector centrality (HEC) of a uniform hypergraph (Benson 2019). Solves Ax^k-1=lambdax^[k-1] with the Ng–Qi–Zhou iteration xleftarrow(Ax^k-1)^[1/(k-1)], which converges to the unique positive eigenvector for a connected…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.h_eigenvector.html

# hatvis.centrality.h_eigenvector

hatvis.centrality.h_eigenvector(*H*, *tol=1e-10*, *max_iter=5000*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/centrality.html#h_eigenvector)

H-eigenvector centrality (HEC) of a uniform hypergraph (Benson 2019).

Solves $\mathcal{A}\mathbf{x}^{k-1}=\lambda\mathbf{x}^{[k-1]}$ with the Ng–Qi–Zhou iteration $\mathbf{x}\leftarrow(\mathcal{A}\mathbf{x}^{k-1})^{[1/(k-1)]}$, which converges to the unique positive eigenvector for a connected hypergraph (Perron–Frobenius theory for tensors). A small shift keeps the iteration aperiodic.
