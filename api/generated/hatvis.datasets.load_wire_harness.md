> Intelligent collaborative manufacturing space of a wire harness assembly benchmark. Reconstruction of the benchmark of Nagy et al.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_wire_harness.html

# hatvis.datasets.load_wire_harness

hatvis.datasets.load_wire_harness()[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/datasets.html#load_wire_harness)

Intelligent collaborative manufacturing space of a wire harness assembly benchmark.

Reconstruction of the benchmark of Nagy et al. (2022): two parallel production lines (Kanban, buffers, four crimping and four assembly stations) with seven operators, six robots, an AGV, four crimping machines, two shared tools, three screwdrivers, five competences and three sensors (camera, RTLS fixture location, machine log). The 70 activities (hyperedges `a1`–`a70`) follow the published activity sequence and types (Tables A.10–A.11); their resource sets were derived from the published process description (who loads, transports, crimps, assembles, hands over; which competence, tool and sensor is involved). The original incidence matrix is confidential, so numerical results of the paper are not expected to be reproduced exactly.

`node_data["type"]`: operator, robot, AGV, machine, tool, screwdriver, competence, sensor. `edge_data`: `type` (activity type code), `description`, `step` (process step) and `line` (1 or 2).

## Examples using `hatvis.datasets.load_wire_harness`

!

[Seriation of the incidence matrix](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_05_seriation.html)

Seriation of the incidence matrix

!

[Biclusters of the manufacturing space](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_06_biclusters.html)

Biclusters of the manufacturing space

!

[Membership-aware layout: similarity with fewer intrusions](https://complexsystemsintelligence.github.io/hatvis/auto_examples/04_similarity/plot_16_membership_layout.html)

Membership-aware layout: similarity with fewer intrusions

!

[s-walks: how strongly are hyperedges connected?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_17_s_walks.html)

s-walks: how strongly are hyperedges connected?

!

[Critical elements of the manufacturing space](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_18_wire_harness_centrality.html)

Critical elements of the manufacturing space

!

[Forming manufacturing cells from the hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_22_cell_formation.html)

Forming manufacturing cells from the hypergraph

!

[h-motifs and their significance](https://complexsystemsintelligence.github.io/hatvis/auto_examples/08_higher_order/plot_28_h_motifs.html)

h-motifs and their significance

!

[Null models: what is structure and what is chance?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/08_higher_order/plot_30_null_models.html)

Null models: what is structure and what is chance?

!

[Covering and hitting: minimal monitoring sets](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_31_sensor_placement.html)

Covering and hitting: minimal monitoring sets
