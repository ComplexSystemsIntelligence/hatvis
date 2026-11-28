import pytest

import hatvis as hv
from hatvis import io


def test_hif_roundtrip(tmp_path):
    H = hv.datasets.load_manufacturing_cps()
    p = tmp_path / "h.json"
    io.write_hif(H, p)
    G = io.read_hif(p)
    assert G == H
    assert G.edge_data["group"].tolist() == H.edge_data["group"].tolist()
    D = hv.DirectedHypergraph({"r": (["a"], ["b", "c"])})
    D2 = io.from_hif(io.to_hif(D))
    assert D2.heads()["r"] == ("b", "c")


def test_hypergodot(tmp_path):
    text = "v1 v2 v3 #WEIGHT: 12 #GROUP: 2023\nv4 v5 #WEIGHT: 8 #GROUP 2022\n"
    H = io.parse_hypergodot(text)
    assert H.weights.tolist() == [12.0, 8.0] and H.edge_data["group"].tolist() == ["2023", "2022"]
    p = tmp_path / "g.txt"
    io.write_hypergodot(H, p)
    assert io.read_hypergodot(p).edge_sets() == H.edge_sets()


def test_spmf():
    I = io.read_spmf_itemsets("1 2 #SUP: 3\n2 3 4 #SUP: 2\n")
    assert I.weights.tolist() == [3.0, 2.0]
    R = io.read_spmf_rules("1 2 ==> 5 #SUP: 3 #CONF: 0.75\n")
    assert R.tails()["R1"] == ("1", "2") and R.weights.tolist() == [0.75]


def test_csv_excel(tmp_path):
    H = hv.datasets.hatvis_example()
    io.write_incidence_csv(H, tmp_path / "a.csv")
    assert io.read_incidence_csv(tmp_path / "a.csv", value_col="value") == H
    io.write_incidence_csv(H, tmp_path / "b.csv", matrix=True)
    assert io.read_incidence_csv(tmp_path / "b.csv", matrix=True) == H
    pytest.importorskip("openpyxl")
    df = hv.datasets.load_electric_car_qfd().relationship.copy()
    df.insert(0, "imp", hv.datasets.load_electric_car_qfd().importance)
    df.to_excel(tmp_path / "q.xlsx")
    Q = io.read_incidence_excel(tmp_path / "q.xlsx", weights_col="imp")
    assert Q.shape == (8, 11) and Q.node_data["weight"].tolist()[0] == 5


def test_networkx_bipartite_roundtrip():
    H = hv.datasets.icms_example()
    G = hv.star_expansion(H)
    assert io.from_bipartite(G) == H


@pytest.mark.parametrize("lib", ["hypernetx", "xgi", "hypergraphx"])
def test_interop(lib):
    pytest.importorskip(lib)
    H = hv.datasets.load_manufacturing_cps()
    to = getattr(io, f"to_{lib}")
    frm = getattr(io, f"from_{lib}")
    G = frm(to(H))
    assert sorted(map(sorted, G.edge_sets())) == sorted(map(sorted, H.edge_sets()))
    assert sorted(G.weights) == sorted(H.weights)


def test_hif_with_xgi():
    xgi = pytest.importorskip("xgi")
    H = hv.datasets.hatvis_example().with_weights([1, 2, 3])
    X = xgi.from_hif_dict(io.to_hif(H))
    back = io.from_hif(xgi.to_hif_dict(X))
    assert sorted(map(sorted, back.edge_sets())) == sorted(map(sorted, H.edge_sets()))
