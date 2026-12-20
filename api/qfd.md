> Quality function deployment (QFD) with hypergraphs. The house of quality relates customer requirements (CR) to design or development parameters (DP) through a relationship matrix A=[a_ik] and couples the parameters through the…

Source: https://complexsystemsintelligence.github.io/hatvis/api/qfd.html

# `hatvis.qfd`

Quality function deployment (QFD) with hypergraphs.

The *house of quality* relates customer requirements (CR) to design or development parameters (DP) through a relationship matrix $\mathbf{A}=[a_{ik}]$ and couples the parameters through the correlation “roof” $\mathbf{C}=[c_{kl}]$. Abonyi and Czvetkó (2022) proposed to read the house as a hypergraph — every parameter is the hyperedge of the requirements it influences — and to choose the parameters to develop by linear programming or by a minimum-cost flow model. Czvetkó and Abonyi (2024) visualized the same hypergraph by vertex similarity (HAT-VIS).

QFD hypergraphs, technical importance, MILP selection, minimum-cost assignment.

## Functions

| [`qfd_hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.qfd_hypergraph.html#hatvis.qfd.qfd_hypergraph)(relationship[, importance, ...]) | Hypergraph of a house of quality: vertices = requirements, hyperedges = parameters. |
|---|---|
| [`generalized_qfd_hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.generalized_qfd_hypergraph.html#hatvis.qfd.generalized_qfd_hypergraph)(relationship[, ...]) | Generalized hypergraph of a house of quality (Abonyi and Czvetkó 2022). |
| [`correlation_hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.correlation_hypergraph.html#hatvis.qfd.correlation_hypergraph)(correlation[, ...]) | Hypergraph of the roof: every parameter is a hyperedge of itself and the parameters it correlates with. |
| [`qfd_select`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.qfd_select.html#hatvis.qfd.qfd_select)(relationship[, costs, ...]) | Choose the development parameters by mixed-integer linear programming (Abonyi and Czvetkó 2022). |
| [`qfd_min_cost_assignment`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.qfd_min_cost_assignment.html#hatvis.qfd.qfd_min_cost_assignment)(relationship[, ...]) | QFD as a minimum-cost flow (assignment) problem. |
| [`technical_importance`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.technical_importance.html#hatvis.qfd.technical_importance)(relationship, importance) | Classical QFD technical importance $t_k=\sum_i\lambda_i a_{ik}$ of every parameter. |
