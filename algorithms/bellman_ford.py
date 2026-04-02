# algorithms/bellman_ford.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Implementación propia del algoritmo de Bellman-Ford

Retorna:
    (distancia_total_en_km, [ruta_de_nodos])

Lanza:
    • networkx.NetworkXUnbounded  si hay ciclo negativo alcanzable
    • networkx.NetworkXNoPath     si no existe camino source→target
"""

import networkx as nx


def shortest_path_bellman_ford(G: nx.Graph,
                               source: str,
                               target: str,
                               weight_key: str = "km"):
    #  Inicialización 
    dist = {n: float("inf") for n in G.nodes}
    pred = {}                               # predecesor para reconstruir camino
    dist[source] = 0.0
    n = len(G.nodes)

    edges = [(u, v, d[weight_key])
             for u, v, d in G.edges(data=True)]

    #  |V|-1 relajaciones 
    for _ in range(n - 1):
        improved = False
        for u, v, w in edges:
            # relajar u→v
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                pred[v] = u
                improved = True
            # relajar v→u  (porque el grafo es no dirigido)
            if dist[v] + w < dist[u]:
                dist[u] = dist[v] + w
                pred[u] = v
                improved = True
        if not improved:        
            break

    #  detección de ciclo negativo 
    for u, v, w in edges:
        if dist[u] + w < dist[v] or dist[v] + w < dist[u]:
            raise nx.NetworkXUnbounded("Ciclo negativo alcanzable detectado")

    #  reconstruir ruta 
    if dist[target] == float("inf"):
        raise nx.NetworkXNoPath(f"No hay camino entre {source} y {target}")

    ruta = []
    nodo = target
    while nodo != source:
        ruta.append(nodo)
        nodo = pred[nodo]
    ruta.append(source)
    ruta.reverse()

    return round(dist[target], 2), ruta
