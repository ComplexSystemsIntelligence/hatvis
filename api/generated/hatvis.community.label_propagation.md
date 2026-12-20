> Label propagation through the incidence structure (after Raghavan et al. 2007). Each hyperedge adopts the weighted majority label of its vertices, then each vertex adopts the weighted majority label of its hyperedges (weights w_e…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.label_propagation.html

# hatvis.community.label_propagation

hatvis.community.label_propagation(*H*, *max_iter=100*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/community.html#label_propagation)

Label propagation through the incidence structure (after Raghavan et al. 2007).

Each hyperedge adopts the weighted majority label of its vertices, then each vertex adopts the weighted majority label of its hyperedges (weights $w_e b_{ie}$); ties are broken at random. Iterates until stable.
