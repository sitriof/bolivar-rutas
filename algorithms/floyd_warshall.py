# algorithms/floyd_warshall.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Floyd-Warshall “desde cero”.
Calcula las distancias mínimas entre *todos* los pares y permite
reconstruir el camino source → target que nos interese.

Retorna:
    (distancia_total_en_km, [ruta_de_nodos])
Lanza:
    • networkx.NetworkXNoPath si no existe camino.
"""

import math
import networkx as nx


def shortest_path_floyd_warshall(G: nx.Graph,
                                 source: str,
                                 target: str,
                                 weight_key: str = "km"):

    #  1. Indexado 
    nodes = list(G.nodes)
    idx   = {n: i for i, n in enumerate(nodes)}
    n     = len(nodes)

    #  2. Matrices 
    # dist[i][j]  = distancia actual i→j
    # nxt[i][j]   = siguiente nodo tras i en la ruta óptima
    dist = [[math.inf] * n for _ in range(n)]
    nxt  = [[None]     * n for _ in range(n)]

    for u in nodes:
        i = idx[u]
        dist[i][i] = 0
        nxt[i][i]  = u

    for u, v, data in G.edges(data=True):
        i, j = idx[u], idx[v]
        w = data.get(weight_key, 1.0)
        # no dirigido → reflejar en ambos sentidos
        dist[i][j] = dist[j][i] = w
        nxt[i][j]  = v
        nxt[j][i]  = u

    #  3. Triple bucle 
    for k in range(n):
        for i in range(n):
            if dist[i][k] == math.inf:
                continue
            for j in range(n):
                alt = dist[i][k] + dist[k][j]
                if alt < dist[i][j]:
                    dist[i][j] = alt
                    nxt[i][j]  = nxt[i][k]

    #  4. Recuperar resultado 
    i, j = idx[source], idx[target]
    if dist[i][j] == math.inf:
        raise nx.NetworkXNoPath(f"No hay camino entre {source} y {target}")

    # reconstrucción del camino
    ruta = [source]
    while source != target:
        source = nxt[idx[source]][j]
        ruta.append(source)

    return round(dist[i][j], 2), ruta
