r"""Quality function deployment (QFD) with hypergraphs.

The *house of quality* relates customer requirements (CR) to design or
development parameters (DP) through a relationship matrix
:math:`\mathbf{A}=[a_{ik}]` and couples the parameters through the correlation
"roof" :math:`\mathbf{C}=[c_{kl}]`. Abonyi and Czvetkó (2022) proposed to read
the house as a hypergraph — every parameter is the hyperedge of the
requirements it influences — and to choose the parameters to develop by
linear programming or by a minimum-cost flow model. Czvetkó and Abonyi (2024)
visualized the same hypergraph by vertex similarity (HAT-VIS).
"""

from __future__ import annotations

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

from .core import Hypergraph

__all__ = ["qfd_hypergraph", "generalized_qfd_hypergraph", "correlation_hypergraph", "qfd_select",
           "qfd_min_cost_assignment", "technical_importance"]


def qfd_hypergraph(relationship: pd.DataFrame, importance=None, weighted: bool = True, name: str | None = None
                   ) -> Hypergraph:
    r"""Hypergraph of a house of quality: vertices = requirements, hyperedges = parameters.

    The incidence value of requirement :math:`i` in parameter :math:`k` is the
    relationship score :math:`a_{ik}` (e.g. 9/3/1), multiplied by the importance
    rating :math:`\lambda_i` when ``importance`` is given (as in HAT-VIS);
    ``weighted=False`` keeps only the 0/1 pattern. The importance is stored in
    ``node_data["importance"]``.
    """
    R = relationship.fillna(0).astype(float)
    if importance is not None:
        imp = pd.Series(importance, index=R.index) if not isinstance(importance, pd.Series) else importance
        imp = imp.reindex(R.index).astype(float)
        M = R.mul(imp, axis=0) if weighted else (R > 0).astype(float)
    else:
        imp = None
        M = R if weighted else (R > 0).astype(float)
    H = Hypergraph.from_incidence(M, name=name)
    if imp is not None:
        H.node_data["importance"] = imp.to_numpy()
    return H


def correlation_hypergraph(correlation: pd.DataFrame, threshold: float = 0.0, name: str | None = None
                           ) -> Hypergraph:
    """Hypergraph of the roof: every parameter is a hyperedge of itself and the parameters it correlates with.

    Only correlations with absolute value above ``threshold`` are used; the
    signed value is kept as the incidence value (the parameter itself gets 1).
    """
    C = correlation.fillna(0).astype(float)
    edges = {}
    for k in C.columns:
        mem = {k: 1.0}
        for l_, val in C[k].items():
            if l_ != k and abs(val) > threshold:
                mem[l_] = float(val)
        edges[k] = {v: abs(x) for v, x in mem.items()}
    return Hypergraph(edges, nodes=list(C.index), name=name)


def generalized_qfd_hypergraph(relationship: pd.DataFrame, correlation: pd.DataFrame | None = None,
                               importance=None, name: str | None = None) -> Hypergraph:
    r"""Generalized hypergraph of a house of quality (Abonyi and Czvetkó 2022).

    Hyperedges may contain other hyperedges: the vertex set is
    :math:`V\cup E` (requirements and parameters) and the hyperedge of
    parameter :math:`k` contains the requirements it influences and the
    parameters it is correlated with, so that the incidence matrix has size
    :math:`(|V|+|E|)\times|E|` and direct and indirect effects can be analyzed
    together. ``node_data["kind"]`` is ``"CR"`` or ``"DP"``.
    """
    R = relationship.fillna(0).astype(float)
    if importance is not None:
        R = R.mul(pd.Series(importance, index=R.index).astype(float), axis=0)
    edges = {}
    for k in R.columns:
        mem = {i: float(v) for i, v in R[k].items() if v != 0}
        if correlation is not None:
            for l_, v in correlation[k].fillna(0).items():
                if l_ != k and v != 0:
                    mem[l_] = abs(float(v))
        edges[k] = mem
    nodes = list(R.index) + list(R.columns)
    H = Hypergraph(edges, nodes=nodes, name=name)
    H.node_data["kind"] = ["CR"] * len(R.index) + ["DP"] * len(R.columns)
    return H


def technical_importance(relationship: pd.DataFrame, importance) -> pd.Series:
    r"""Classical QFD technical importance :math:`t_k=\sum_i\lambda_i a_{ik}` of every parameter."""
    R = relationship.fillna(0).astype(float)
    imp = pd.Series(importance, index=R.index).astype(float)
    return R.mul(imp, axis=0).sum().rename("technical importance")


def qfd_select(relationship: pd.DataFrame, costs=None, correlation: pd.DataFrame | None = None,
               requirement=None, budget: float | None = None, max_actions: int | None = None,
               objective: str = "max_satisfaction") -> pd.DataFrame:
    r"""Choose the development parameters by mixed-integer linear programming (Abonyi and Czvetkó 2022).

    Binary :math:`u_k=1` if parameter :math:`k` is developed. The correlation
    roof spreads the effect: :math:`\tilde u_l=\sum_k c_{lk}u_k` (with
    :math:`c_{kk}=1`), and the satisfaction of requirement :math:`i` is
    :math:`y_i=\sum_l a_{il}\tilde u_l`.

    * ``objective="max_satisfaction"``: :math:`\max\sum_i y_i` subject to the budget
      :math:`\sum_k c_k u_k\le C`, at most ``max_actions`` parameters and
      :math:`y_i\ge\lambda_i` (``requirement``, optional);
    * ``objective="min_cost"``: :math:`\min\sum_k c_k u_k` subject to
      :math:`y_i\ge\lambda_i`.

    Returns a table with the decision, cost and the contribution of every
    parameter; ``.attrs`` holds the total satisfaction, total cost and the
    satisfaction vector.
    """
    A = relationship.fillna(0).astype(float)
    dps = list(A.columns)
    m = len(dps)
    c = np.ones(m) if costs is None else pd.Series(costs, index=dps).astype(float).to_numpy()
    Cm = np.eye(m)
    if correlation is not None:
        Cm = Cm + correlation.reindex(index=dps, columns=dps).fillna(0).to_numpy(float) * (1 - np.eye(m))
    E = A.to_numpy() @ Cm  # y = E u
    cons = []
    if budget is not None:
        cons.append(LinearConstraint(c[None, :], -np.inf, budget))
    if max_actions is not None:
        cons.append(LinearConstraint(np.ones((1, m)), -np.inf, max_actions))
    if requirement is not None:
        lam = pd.Series(requirement, index=A.index).astype(float).to_numpy()
        cons.append(LinearConstraint(E, lam, np.inf))
    if objective == "max_satisfaction":
        obj = -E.sum(axis=0)
    elif objective == "min_cost":
        if requirement is None:
            raise ValueError("min_cost needs the requirement levels")
        obj = c
    else:
        raise ValueError("objective must be 'max_satisfaction' or 'min_cost'")
    res = milp(c=obj, constraints=cons, integrality=np.ones(m), bounds=Bounds(0, 1))
    if not res.success:
        raise ValueError(f"infeasible QFD model: {res.message}")
    u = np.round(res.x).astype(int)
    y = E @ u
    out = pd.DataFrame({"selected": u.astype(bool), "cost": c, "contribution": E.sum(axis=0)}, index=dps)
    out.attrs.update(satisfaction=float(y.sum()), cost=float(c @ u),
                     requirement_satisfaction=pd.Series(y, index=A.index))
    return out


def qfd_min_cost_assignment(relationship: pd.DataFrame, costs=None, demand=None) -> pd.DataFrame:
    r"""QFD as a minimum-cost flow (assignment) problem.

    A network source :math:`\to` parameters :math:`\to` requirements :math:`\to`
    sink is built: every parameter can serve at most one requirement (capacity
    1, cost :math:`c_k`), a parameter can be assigned only to a requirement it
    influences, and requirement :math:`i` needs ``demand[i]`` parameters
    (default 1). The minimum-cost flow selects the cheapest parameters that
    satisfy all requirements — pairwise assignments only, which is why this
    model misses the group effects that the hypergraph view reveals
    (Abonyi and Czvetkó 2022).
    """
    A = relationship.fillna(0).astype(float)
    dps, crs = list(A.columns), list(A.index)
    c = pd.Series(1.0 if costs is None else costs, index=dps).astype(float)
    dem = pd.Series(1 if demand is None else demand, index=crs).astype(int)
    G = nx.DiGraph()
    total = int(dem.sum())
    G.add_node("source", demand=-total)
    G.add_node("sink", demand=total)
    scale = 1000  # networkx needs integer costs
    for k in dps:
        G.add_edge("source", ("DP", k), capacity=1, weight=int(round(c[k] * scale)))
        for i in crs:
            if A.loc[i, k] > 0:
                G.add_edge(("DP", k), ("CR", i), capacity=1, weight=0)
    for i in crs:
        G.add_edge(("CR", i), "sink", capacity=int(dem[i]), weight=0)
    flow = nx.min_cost_flow(G)
    rows = []
    for k in dps:
        for i in crs:
            if flow[("DP", k)].get(("CR", i), 0) > 0:
                rows.append({"parameter": k, "requirement": i, "cost": c[k], "relationship": A.loc[i, k]})
    df = pd.DataFrame(rows)
    df.attrs["cost"] = float(df["cost"].sum()) if len(df) else 0.0
    return df
