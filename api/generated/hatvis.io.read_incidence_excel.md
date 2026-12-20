> Read an incidence matrix from an Excel sheet (vertices in rows, hyperedges in columns). weights_col names a column of vertex weights (for example the importance rating of a QFD house of quality);

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.io.read_incidence_excel.html

# hatvis.io.read_incidence_excel

hatvis.io.read_incidence_excel(*path*, *sheet_name=0*, *index_col=0*, *header=0*, *weights_col=None*, ***kwargs*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/io.html#read_incidence_excel)

Read an incidence matrix from an Excel sheet (vertices in rows, hyperedges in columns).

`weights_col` names a column of vertex weights (for example the importance rating of a QFD house of quality); it is removed from the matrix and stored in `node_data["weight"]`. Requires `openpyxl`.
