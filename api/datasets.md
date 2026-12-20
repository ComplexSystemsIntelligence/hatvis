> Built-in example data and synthetic generators. hatvis_example() – the five-vertex example of the HAT-VIS paper; icms_example() – the operator/activity example of Nagy et al. (2022);

Source: https://complexsystemsintelligence.github.io/hatvis/api/datasets.html

# `hatvis.datasets`

Built-in example data and synthetic generators.

## Published examples

- [`hatvis_example()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.hatvis_example.html#hatvis.datasets.hatvis_example) – the five-vertex example of the HAT-VIS paper;

- [`icms_example()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.icms_example.html#hatvis.datasets.icms_example) – the operator/activity example of Nagy et al. (2022);

- [`load_electric_car_qfd()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_electric_car_qfd.html#hatvis.datasets.load_electric_car_qfd) – the house of quality of an autonomous electric car, the case study of HAT-VIS (Czvetkó and Abonyi 2024);

- [`load_manufacturing_cps()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_manufacturing_cps.html#hatvis.datasets.load_manufacturing_cps) – the cyber-physical production example of HyperGodot (incidence matrix and human/machine groups as published);

- [`load_wire_harness()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_wire_harness.html#hatvis.datasets.load_wire_harness) – the intelligent collaborative manufacturing space of a wire harness assembly benchmark (Nagy et al. 2022), reconstructed from the published process description and activity list.

## Synthetic data

- [`make_news_transactions()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.make_news_transactions.html#hatvis.datasets.make_news_transactions) – theme co-occurrence of news articles with planted narratives that change over time (a stand-in for GDELT-type data).

The example data sets of the book and of the papers integrated into the toolbox.

## Classes

| [`Bunch`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.Bunch.html#hatvis.datasets.Bunch) | Dictionary with attribute access (like `sklearn.utils.Bunch`). |
|---|---|

## Functions

| [`hatvis_example`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.hatvis_example.html#hatvis.datasets.hatvis_example)() | The example hypergraph of the HAT-VIS paper (Czvetkó and Abonyi 2024, Table 2). |
|---|---|
| [`icms_example`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.icms_example.html#hatvis.datasets.icms_example)() | Operators and activities (Nagy et al. 2022, Fig. |
| [`load_electric_car_qfd`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_electric_car_qfd.html#hatvis.datasets.load_electric_car_qfd)([short_labels]) | House of quality of an autonomous electric car, the case study of HAT-VIS. |
| [`load_manufacturing_cps`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_manufacturing_cps.html#hatvis.datasets.load_manufacturing_cps)() | Cyber-physical production example of HyperGodot (Ficsor et al. 2025, Tables 5–6). |
| [`load_wire_harness`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_wire_harness.html#hatvis.datasets.load_wire_harness)() | Intelligent collaborative manufacturing space of a wire harness assembly benchmark. |
| [`make_news_transactions`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.make_news_transactions.html#hatvis.datasets.make_news_transactions)([n_per_period, ...]) | Synthetic news articles described by their themes (a stand-in for GDELT-type data). |
