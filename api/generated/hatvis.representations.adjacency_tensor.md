> Adjacency tensor of a k-uniform hypergraph (Cooper and Dutle 2012). A_i_1… i_k=w_e/(k-1)! if {i_1,…,i_k}=e∈ E, zero otherwise. The tensor has n^k entries, so this function is meant for small hypergraphs;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.representations.adjacency_tensor.html

# hatvis.representations.adjacency_tensor

hatvis.representations.adjacency_tensor(*H*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/representations.html#adjacency_tensor)

Adjacency tensor of a $k$-uniform hypergraph (Cooper and Dutle 2012).

$\mathcal{A}_{i_1\dots i_k}=w_e/(k-1)!$ if $\{i_1,\dots,i_k\}=e\in E$, zero otherwise. The tensor has $n^k$ entries, so this function is meant for small hypergraphs; [`tensor_apply()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.representations.tensor_apply.html#hatvis.representations.tensor_apply) evaluates $\mathcal{A}\mathbf{x}^{k-1}$ without forming it.
