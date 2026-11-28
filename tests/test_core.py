import numpy as np
import pandas as pd
import pytest

import hatvis as hv
from hatvis import DirectedHypergraph, Hypergraph, TemporalHypergraph


@pytest.fixture
def H():
    return hv.datasets.hatvis_example()


def test_construction_forms():
    a = Hypergraph([["x", "y"], ["y", "z", "w"]])
    b = Hypergraph({"e0": ["x", "y"], "e1": ["y", "z", "w"]})
    c = Hypergraph.from_incidence(a.to_dataframe())
    d = Hypergraph.from_dataframe(pd.DataFrame({"n": ["x", "y", "y", "z", "w"], "e": ["e0", "e0", "e1", "e1", "e1"]}),
                                  "n", "e")
    assert a == b == c == d
    w = Hypergraph({"e": {"x": 0.5, "y": 1.0}})
    assert w.is_weighted and w.incidence.toarray().ravel().tolist() == [0.5, 1.0]
    with pytest.raises(TypeError):
        Hypergraph(["ab"])
    with pytest.raises(ValueError):
        Hypergraph([["a"]], edge_labels=["x", "y"])


def test_basic_numbers(H):
    assert H.shape == (5, 3)
    assert H.edge_sizes().tolist() == [3, 3, 3]
    assert H.degrees().tolist() == [2, 2, 2, 2, 1]
    assert H.is_uniform() and H.rank() == 3
    assert H.members("e3") == ("v3", "v4", "v5")
    assert H.memberships("v3") == ("e1", "e3")
    s = H.summary()
    assert s["incidences"] == 9 and s["duplicate hyperedges"] == 0


def test_dual_is_involution(H):
    D = H.dual()
    assert D.shape == (3, 5)
    np.testing.assert_array_equal(D.incidence.toarray(), H.incidence.toarray().T)
    assert D.dual() == H


def test_restrict_collapse_toplexes():
    H = Hypergraph([["a", "b"], ["a", "b"], ["a", "b", "c"], ["c"]], weights=[1, 2, 1, 1])
    C = H.collapse()
    assert C.n_edges == 3 and C.weights.tolist() == [3.0, 1.0, 1.0]
    assert C.edge_data["multiplicity"].tolist() == [2, 1, 1]
    T = H.toplexes()
    assert T.edge_sets() == [frozenset("abc")]
    R = H.restrict_nodes(["a", "c"])
    assert R.edge_sizes().tolist() == [1, 1, 2, 1]
    Hc, classes = Hypergraph([["a", "b", "c"], ["a", "b"]]).collapse_nodes()
    assert classes["a"] == ["a", "b"] and Hc.n_nodes == 2


def test_alpha_cut_and_filters():
    H = Hypergraph({"e1": {"a": 0.9, "b": 0.4}, "e2": {"b": 1.0, "c": 0.6}})
    A = H.alpha_cut(0.5)
    assert A.edge_dict() == {"e1": ("a",), "e2": ("b", "c")}
    assert H.filter_edges(min_size=2).n_edges == 2
    assert H.filter_edges(predicate=lambda e, m: "a" in m).edges == ["e1"]


def test_union_and_relabel(H):
    U = hv.union(H, Hypergraph({"e1": ["v5", "z"]}))
    assert U.n_edges == 4 and "e1'" in U.edges and "z" in U.nodes
    R = H.relabel(nodes={"v1": "A"}, edges={"e1": "E"})
    assert "A" in R.nodes and "E" in R.edges


def test_directed_and_temporal():
    D = DirectedHypergraph([(["a", "b"], ["c"]), (["c"], ["d"])])
    assert D.to_undirected().edge_dict() == {"e0": ("a", "b", "c"), "e1": ("c", "d")}
    assert D.reverse().tails()["e0"] == ("c",)
    T = TemporalHypergraph([["a", "b"], ["a", "b"], ["b", "c"]], times=[0, 1, 1])
    assert T.times == [0, 1]
    assert T.at(1).n_edges == 2
    assert T.aggregate().weights.tolist() == [2.0, 1.0]
    assert T.window(0, 1).n_edges == 1
