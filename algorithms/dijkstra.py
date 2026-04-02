# algorithms/dijkstra.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Implementación *propia* del algoritmo de Dijkstra
sobre un grafo de NetworkX, sin llamar a helpers internos.

Devuelve:
    (distancia_total_en_km, [ruta_de_nodos])
"""

import heapq
import networkx as nx


def shortest_path_dijkstra(G: nx.Graph, source: str, target: str, weight_key: str = "km"):
    #  Inicialización 
    dist = {n: float("inf") for n in G.nodes}
    prev = {}                               # para reconstruir camino
    dist[source] = 0.0

    # Cola de prioridad (min-heap): (distancia_actual, nodo)
    pq = [(0.0, source)]
    visitados = set()

    #  Bucle principal 
    while pq:
        d_actual, u = heapq.heappop(pq)

        if u in visitados:          # entrada obsoleta
            continue
        visitados.add(u)

        if u == target:             # ya llegamos — óptimo
            break

        for v, attrs in G[u].items():
            peso = attrs.get(weight_key, 1.0)
            alternativa = d_actual + peso

            if alternativa < dist[v]:
                dist[v] = alternativa
                prev[v] = u
                heapq.heappush(pq, (alternativa, v))

    #  Reconstruir ruta 
    if dist[target] == float("inf"):
        raise nx.NetworkXNoPath(f"No hay camino entre {source} y {target}")

    ruta = []
    nodo = target
    while nodo != source:
        ruta.append(nodo)
        nodo = prev[nodo]
    ruta.append(source)
    ruta.reverse()

    return round(dist[target], 2), ruta
