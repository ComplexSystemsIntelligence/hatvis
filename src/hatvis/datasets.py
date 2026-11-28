"""Built-in example data and synthetic generators.

Published examples
------------------
* :func:`hatvis_example` – the five-vertex example of the HAT-VIS paper;
* :func:`icms_example` – the operator/activity example of Nagy et al. (2022);
* :func:`load_electric_car_qfd` – the house of quality of an autonomous
  electric car (relationships and importance ratings of Rampal et al. 2022),
  the case study of HAT-VIS;
* :func:`load_manufacturing_cps` – the cyber-physical production example of
  HyperGodot (incidence matrix and human/machine groups as published);
* :func:`load_wire_harness` – the intelligent collaborative manufacturing
  space of a wire harness assembly benchmark (Nagy et al. 2022), reconstructed
  from the published process description and activity list.

Synthetic data
--------------
* :func:`make_news_transactions` – theme co-occurrence of news articles with
  planted narratives that change over time (a stand-in for GDELT-type data).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .core import Hypergraph, TemporalHypergraph

__all__ = ["Bunch", "hatvis_example", "icms_example", "load_electric_car_qfd", "load_manufacturing_cps",
           "load_wire_harness", "make_news_transactions"]


class Bunch(dict):
    """Dictionary with attribute access (like ``sklearn.utils.Bunch``)."""

    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError as exc:
            raise AttributeError(key) from exc

    def __dir__(self):
        return list(self.keys())


def hatvis_example() -> Hypergraph:
    """The example hypergraph of the HAT-VIS paper (Czvetkó and Abonyi 2024, Table 2).

    Five vertices and three hyperedges: ``e1 = {v1, v2, v3}``,
    ``e2 = {v1, v2, v4}``, ``e3 = {v3, v4, v5}``.
    """
    return Hypergraph({"e1": ["v1", "v2", "v3"], "e2": ["v1", "v2", "v4"], "e3": ["v3", "v4", "v5"]},
                      name="HAT-VIS example")


def icms_example() -> Hypergraph:
    """Operators and activities (Nagy et al. 2022, Fig. 3): ``e1={o1,o2}``, ``e2={o1,a1}``, ``e3={a1,a2,o2}``."""
    H = Hypergraph({"e1": ["o1", "o2"], "e2": ["o1", "a1"], "e3": ["a1", "a2", "o2"]},
                   nodes=["o1", "o2", "a1", "a2"], name="ICMS example")
    H.node_data["type"] = ["operator", "operator", "activity", "activity"]
    return H


_EC_CR = ["Autonomous Driving Quality and Reliability", "Fast Battery Charging Time", "Travel Time Should Be Less",
          "Obstacle Avoidance", "User Friendly Interface", "More Boot Space", "Good Braking System",
          "Efficient Safety System"]
_EC_ES = ["LiDAR", "GPS Navigation", "BMS", "Grid Charging", "Sensors", "Algorithms", "Classification Of Vehicle",
          "Number of Seats", "Type of Brakes", "Airbags", "SRS"]
_EC_IMP = [5, 4, 3, 4, 3, 2, 4, 5]
_EC_REL = [
    [9, 9, 3, 3, 9, 9, 0, 0, 0, 1, 1],
    [0, 0, 9, 9, 0, 0, 3, 0, 0, 0, 0],
    [3, 9, 0, 0, 0, 0, 3, 1, 0, 0, 0],
    [9, 0, 0, 0, 9, 3, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 9, 0, 0, 0, 0, 0],
    [0, 0, 3, 0, 0, 0, 9, 9, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 3, 0, 9, 0, 0],
    [1, 0, 0, 0, 3, 3, 3, 0, 0, 9, 9],
]


def load_electric_car_qfd(short_labels: bool = True) -> Bunch:
    """House of quality of an autonomous electric car, the case study of HAT-VIS.

    Eight customer requirements (CR1–CR8) with importance ratings 2–5, eleven
    engineering specifications (ES1–ES11) and relationship scores 9/3/1/0, as
    given by Rampal et al. (2022) and used by Czvetkó and Abonyi (2024).

    Returns a :class:`Bunch` with ``relationship`` (DataFrame CR x ES),
    ``importance`` (Series), ``names`` (label -> full name), ``hypergraph``
    (vertices = requirements, hyperedges = specifications, incidence =
    relationship x importance, as in HAT-VIS) and ``DESCR``.
    """
    cr = [f"CR{i + 1}" for i in range(8)] if short_labels else _EC_CR
    es = [f"ES{k + 1}" for k in range(11)] if short_labels else _EC_ES
    R = pd.DataFrame(_EC_REL, index=cr, columns=es, dtype=float)
    imp = pd.Series(_EC_IMP, index=cr, name="importance", dtype=float)
    names = dict(zip(cr, _EC_CR, strict=True)) | dict(zip(es, _EC_ES, strict=True))
    from .qfd import qfd_hypergraph
    H = qfd_hypergraph(R, imp, name="electric car QFD")
    return Bunch(relationship=R, importance=imp, names=names, hypergraph=H,
                 DESCR="Autonomous electric car house of quality (Rampal et al. 2022; HAT-VIS case study).")


_CPS_VERTICES = {"W1": "Engineer1", "W2": "Engineer2", "W3": "Operator1", "W4": "Operator2", "R1": "Robot1",
                 "R2": "Robot2", "C1": "ComponentA", "C2": "ComponentB", "C3": "ComponentC", "C4": "ComponentD",
                 "FP": "FinalProduct", "SW": "SimulationSoftware", "M1": "CNCmachine", "M2": "WeldingStation",
                 "I": "InspectionSystem"}
_CPS_EDGES = {
    "E1": (["W1", "C1", "SW"], "ComponentA 3D model design", "H", 15),
    "E2": (["W2", "C1", "SW"], "Simulation test", "H", 10),
    "E3": (["W3", "C1", "C2", "M1"], "CNC milling", "M", 25),
    "E4": (["R1", "C2", "C3", "M2"], "Robotic welding", "M", 20),
    "E5": (["W4", "C2", "C3", "C4", "FP"], "Assembly", "H", 30),
    "E6": (["R2", "C3", "FP", "I"], "Automated quality control", "H", 15),
    "E7": (["W4", "C3", "FP"], "Final inspection", "H", 15),
}


def load_manufacturing_cps() -> Hypergraph:
    """Cyber-physical production example of HyperGodot (Ficsor et al. 2025, Tables 5–6).

    Fifteen entities (workers, robots, components, software, machines) and
    seven tasks. ``edge_data`` holds the task name and the automation group
    (``"H"`` human, ``"M"`` machine) as assigned in the publication (which
    lists E6 among the human tasks). The weights are processing times in
    minutes; the publication gives only E5 = 30 min and the group totals (85
    and 45 min), so the other individual times are illustrative values that
    respect these totals.
    """
    edges = {e: v[0] for e, v in _CPS_EDGES.items()}
    H = Hypergraph(edges, nodes=list(_CPS_VERTICES), weights=[v[3] for v in _CPS_EDGES.values()],
                   name="cyber-physical production")
    H.edge_data["task"] = [v[1] for v in _CPS_EDGES.values()]
    H.edge_data["group"] = [v[2] for v in _CPS_EDGES.values()]
    H.node_data["name"] = list(_CPS_VERTICES.values())
    H.node_data["type"] = ["worker"] * 4 + ["robot"] * 2 + ["material"] * 5 + ["software", "machine", "machine",
                                                                                "machine"]
    return H


_WH_TYPES = {
    "t2": "Laying in a U-channel", "t4": "Laying wire(s) onto the harness jig", "t9": "Inserting into a tube or sleeve",
    "t11": "Screw fastening of a wire terminal", "t16": "Loading of the AGV", "t17": "Transportation",
    "t18": "Manual handling of a wire from a buffer", "t19": "Positioning of a crimp into a vise",
    "t20": "Inserting a wire into a crimp", "t21": "Starting a machine", "t22": "Crimping",
    "t23": "Manual handling of a semi-finished product", "t24": "Handover of a semi-finished product",
    "t25": "Positioning of a crimp into a fixture",
    "t26": "Manual handling of a semi-finished product into a buffer",
}


def load_wire_harness() -> Hypergraph:
    """Intelligent collaborative manufacturing space of a wire harness assembly benchmark.

    Reconstruction of the benchmark of Nagy et al. (2022): two parallel
    production lines (Kanban, buffers, four crimping and four assembly
    stations) with seven operators, six robots, an AGV, four crimping
    machines, two shared tools, three screwdrivers, five competences and three
    sensors (camera, RTLS fixture location, machine log). The 70 activities
    (hyperedges ``a1``–``a70``) follow the published activity sequence and
    types (Tables A.10–A.11); their resource sets were derived from the
    published process description (who loads, transports, crimps, assembles,
    hands over; which competence, tool and sensor is involved). The original
    incidence matrix is confidential, so numerical results of the paper are
    not expected to be reproduced exactly.

    ``node_data["type"]``: operator, robot, AGV, machine, tool, screwdriver,
    competence, sensor. ``edge_data``: ``type`` (activity type code),
    ``description``, ``step`` (process step) and ``line`` (1 or 2).
    """
    lines = [
        dict(crimp1="O2", asm1="O3", r_asm1="R1", crimp2="R2", asm2="O4", r_asm2="R3", m1="M1", m2="M2",
             d1="D1", d2="D2", start="O1", end="O1", b=("Buffer1", "Buffer2", "Buffer3", "Buffer4", "Buffer9"),
             st=("Crimping1", "Assembly1", "Crimping2", "Assembly2")),
        dict(crimp1="O5", asm1="O6", r_asm1="R4", crimp2="R5", asm2="O7", r_asm2="R6", m1="M3", m2="M4",
             d1="D1", d2="D3", start="O1", end="O1", b=("Buffer5", "Buffer6", "Buffer7", "Buffer8", "Buffer9"),
             st=("Crimping3", "Assembly3", "Crimping4", "Assembly4")),
    ]
    acts: list[tuple[list, str, str, int]] = []

    def transport(loader, unloader, step, line):
        acts.append(([loader, "AGV", "C8", "S1"], "t16", step, line))
        acts.append((["AGV", "S2"], "t17", step, line))
        acts.append(([unloader, "AGV", "C8", "S1"], "t16", step, line))

    def crimping(worker, machine, buf, st, line):
        acts.append(([worker, "S1"], "t18", f"{buf} - {st}", line))
        acts.append(([worker, machine, "C7", "S2"], "t19", st, line))
        acts.append(([worker, machine, "C7", "S3"], "t20", st, line))
        acts.append(([worker, machine, "C7", "S3"], "t21", st, line))
        acts.append(([worker, machine, "C7"], "t22", st, line))
        acts.append(([worker, machine, "C7"], "t23", st, line))

    def assembly(op, robot, driver, st, line):
        acts.append(([op, "C3", "S2"], "t25", st, line))
        acts.append(([op, robot, "C1", "E1", "S2"], "t2", st, line))
        acts.append(([op, robot, "C1", "E1", "S2"], "t4", st, line))
        acts.append(([op, robot, "E6", "S2"], "t9", st, line))
        acts.append(([op, robot, "C6", driver, "S3"], "t11", st, line))

    for k, L in enumerate(lines, start=1):
        b1, b2, b3, b4, b9 = L["b"]
        c1, a1, c2, a2 = L["st"]
        transport(L["start"], L["crimp1"], f"Kanban - {b1}", k)
        crimping(L["crimp1"], L["m1"], b1, c1, k)
        acts.append(([L["crimp1"], L["asm1"], "S1"], "t24", f"{c1} - {a1}", k))
        assembly(L["asm1"], L["r_asm1"], L["d1"], a1, k)
        acts.append(([L["asm1"], "S1"], "t26", f"{a1} - {b2}", k))
        transport(L["asm1"], L["crimp2"], f"{b2} - {b3}", k)
        crimping(L["crimp2"], L["m2"], b3, c2, k)
        acts.append(([L["crimp2"], L["asm2"], "S1"], "t24", f"{c2} - {a2}", k))
        assembly(L["asm2"], L["r_asm2"], L["d2"], a2, k)
        acts.append(([L["asm2"], "S1"], "t26", f"{a2} - {b4}", k))
        transport(L["asm2"], L["end"], f"{b4} - {b9}", k)
    labels = [f"a{i + 1}" for i in range(len(acts))]
    nodes = ([f"O{i}" for i in range(1, 8)] + [f"R{i}" for i in range(1, 7)] + ["AGV"]
             + [f"M{i}" for i in range(1, 5)] + ["E1", "E6"] + ["D1", "D2", "D3"]
             + ["C1", "C3", "C6", "C7", "C8"] + ["S1", "S2", "S3"])
    H = Hypergraph([a[0] for a in acts], edge_labels=labels, nodes=nodes, name="wire harness ICMS")
    H.edge_data["type"] = [a[1] for a in acts]
    H.edge_data["description"] = [_WH_TYPES[a[1]] for a in acts]
    H.edge_data["step"] = [a[2] for a in acts]
    H.edge_data["line"] = [a[3] for a in acts]
    kinds = {"O": "operator", "R": "robot", "A": "AGV", "M": "machine", "E": "tool", "D": "screwdriver",
             "C": "competence", "S": "sensor"}
    H.node_data["type"] = [kinds[v[0]] for v in nodes]
    return H


_THEMES = {
    "climate": ["CLIMATE", "EMISSIONS", "TEMPERATURE", "IPCC"],
    "energy": ["ENERGY", "COAL", "RENEWABLES", "OIL_GAS"],
    "finance": ["FINANCE", "LOSS_DAMAGE", "AID", "DEVELOPING"],
    "policy": ["SUMMIT", "AGREEMENT", "NEGOTIATION", "PLEDGE"],
    "impacts": ["FLOOD", "DROUGHT", "WILDFIRE", "HEATWAVE"],
    "society": ["PROTEST", "YOUTH", "HEALTH", "MIGRATION"],
}


def make_news_transactions(n_per_period: int = 120, periods=("2021", "2022", "2023"), random_state=None
                           ) -> TemporalHypergraph:
    """Synthetic news articles described by their themes (a stand-in for GDELT-type data).

    Each article (hyperedge) mixes one or two *narratives* (theme groups) and
    some background themes; the popularity of the narratives changes over the
    periods (e.g. finance and loss-and-damage grow, energy shifts), so frequent
    patterns, communities and their evolution can be studied. Returns a
    :class:`~hatvis.core.TemporalHypergraph` with ``edge_data["time"]`` and the
    planted ``narrative`` of each article.
    """
    rng = np.random.default_rng(random_state)
    names = list(_THEMES)
    base = np.array([3.0, 2.5, 1.0, 2.5, 1.5, 1.0])
    trend = np.array([0.0, -0.3, 1.0, 0.0, 0.6, 0.3])
    all_themes = [t for g in _THEMES.values() for t in g]
    edges, times, narr = [], [], []
    for p, period in enumerate(periods):
        w = np.maximum(base + trend * p, 0.1)
        w = w / w.sum()
        for _ in range(n_per_period):
            k = 1 if rng.random() < 0.6 else 2
            groups = rng.choice(len(names), size=k, replace=False, p=w)
            themes = set()
            for g in groups:
                pool = _THEMES[names[g]]
                themes |= set(rng.choice(pool, size=rng.integers(2, len(pool) + 1), replace=False))
            if rng.random() < 0.35:
                themes.add(str(rng.choice(all_themes)))
            edges.append(sorted(themes))
            times.append(period)
            narr.append("+".join(sorted(names[g] for g in groups)))
    labels = [f"A{i + 1}" for i in range(len(edges))]
    T = TemporalHypergraph(edges, times=times, edge_labels=labels, nodes=all_themes, name="news themes")
    T.edge_data["narrative"] = narr
    T.node_data["group"] = [g for g, ts in _THEMES.items() for _ in ts]
    return T
