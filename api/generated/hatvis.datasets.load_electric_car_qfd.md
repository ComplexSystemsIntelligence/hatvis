> House of quality of an autonomous electric car, the case study of HAT-VIS. Eight customer requirements (CR1–CR8) with importance ratings 2–5, eleven engineering specifications (ES1–ES11) and relationship scores 9/3/1/0, as used…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.load_electric_car_qfd.html

# hatvis.datasets.load_electric_car_qfd

hatvis.datasets.load_electric_car_qfd(*short_labels=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/datasets.html#load_electric_car_qfd)

House of quality of an autonomous electric car, the case study of HAT-VIS.

Eight customer requirements (CR1–CR8) with importance ratings 2–5, eleven engineering specifications (ES1–ES11) and relationship scores 9/3/1/0, as used by Czvetkó and Abonyi (2024).

Returns a [`Bunch`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.datasets.Bunch.html#hatvis.datasets.Bunch) with `relationship` (DataFrame CR x ES), `importance` (Series), `names` (label -> full name), `hypergraph` (vertices = requirements, hyperedges = specifications, incidence = relationship x importance, as in HAT-VIS) and `DESCR`.

## Examples using `hatvis.datasets.load_electric_car_qfd`

!

[HAT-VIS case study: developing an autonomous electric car](https://complexsystemsintelligence.github.io/hatvis/auto_examples/04_similarity/plot_15_electric_car.html)

HAT-VIS case study: developing an autonomous electric car

!

[QFD: which specifications should be developed?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_34_qfd_optimization.html)

QFD: which specifications should be developed?
