> Hyper-coreness R(i)=Σ_mC_m(i)/k_max(m) (Mancastroppa et al. 2023). C_m(i) is the m-core number of vertex i (hypercore_numbers()) and k_max(m) its maximum over the vertices; the sum runs over m=2,…,|e|_max by default.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.hypercoreness.html

# hatvis.centrality.hypercoreness

hatvis.centrality.hypercoreness(*H*, *m_values=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/centrality.html#hypercoreness)

Hyper-coreness $R(i)=\sum_{m}C_m(i)/k_{\max}(m)$ (Mancastroppa et al. 2023).

$C_m(i)$ is the $m$-core number of vertex $i$ ([`hypercore_numbers()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.hypercore_numbers.html#hatvis.centrality.hypercore_numbers)) and $k_{\max}(m)$ its maximum over the vertices; the sum runs over $m=2,\dots,|e|_{\max}$ by default.
