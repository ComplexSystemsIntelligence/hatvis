> Normalized hypergraph cut of a vertex set S (Zhou et al. 2006). Ncut(S)=vol,partial S,big(tfrac1vol,S+tfrac1vol,S^cbig) with vol,partial S=Σ_e w_e,|ecap S|,|ecap S^c|/|e|.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.partition.normalized_cut.html

# hatvis.partition.normalized_cut

hatvis.partition.normalized_cut(*H*, *subset*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/partition.html#normalized_cut)

Normalized hypergraph cut of a vertex set $S$ (Zhou et al. 2006).

$\mathrm{Ncut}(S)=\mathrm{vol}\,\partial S\,\big(\tfrac{1}{\mathrm{vol}\,S}+\tfrac{1}{\mathrm{vol}\,S^c}\big)$ with $\mathrm{vol}\,\partial S=\sum_e w_e\,|e\cap S|\,|e\cap S^c|/|e|$.

## Examples using `hatvis.partition.normalized_cut`

!

[Balanced partitioning and normalized cuts](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_23_partitioning.html)

Balanced partitioning and normalized cuts
