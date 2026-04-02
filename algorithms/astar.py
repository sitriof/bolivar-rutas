# algorithms/astar.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Implementación propia del algoritmo A* (A-Star).

– Usa una heurística admisible basada en la distancia geodésica
  aproximada (fórmula de Haversine) entre dos nodos.
– Funciona sobre un grafo NetworkX con peso de arista 'km'.

Retorna:
    (distancia_total_en_km, [ruta_de_nodos])
"""

import math
import heapq
import networkx as nx


#  Heurística: distancia Haversine 
def _haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0  # radio medio de la Tierra en km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = math.sin(dlat / 2) ** 2 + \
        math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * \
        math.sin(dlon / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def _heuristica(G, u, v):
    """Distancia euclídea sobre la esfera entre nodos u y v."""
    lat_u, lon_u = G.nodes[u]["pos"]
    lat_v, lon_v = G.nodes[v]["pos"]
    return _haversine_km(lat_u, lon_u, lat_v, lon_v)


#  Algoritmo A* 
def shortest_path_astar(G: nx.Graph,
                        source: str,
                        target: str,
                        weight_key: str = "km"):
    """
    Parameters
    ----------
    G : networkx.Graph   (nodos deben tener atributo 'pos' = (lat, lon))
    source, target : str
    weight_key : str     (nombre del atributo de peso en la arista)

    Returns
    -------
    tuple[float, list[str]]   (distancia, ruta)
    """
    # g(n): coste real desde la fuente
    g_score = {n: float("inf") for n in G.nodes}
    g_score[source] = 0.0

    # f(n) = g(n) + h(n)
    f_score = {n: float("inf") for n in G.nodes}
    f_score[source] = _heuristica(G, source, target)

    # open set como min-heap
    open_heap = [(f_score[source], source)]
    came_from = {}

    cerrados = set()

    while open_heap:
        _, current = heapq.heappop(open_heap)

        if current in cerrados:
            continue
        cerrados.add(current)

        if current == target:
            # reconstruir ruta
            ruta = [current]
            while current in came_from:
                current = came_from[current]
                ruta.append(current)
            ruta.reverse()
            return round(g_score[target], 2), ruta

        # explorar vecinos
        for neighbor, attrs in G[current].items():
            tentative_g = g_score[current] + attrs.get(weight_key, 1.0)

            if tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + _heuristica(G, neighbor, target)
                heapq.heappush(open_heap, (f_score[neighbor], neighbor))

    # si salimos del bucle → sin camino
    raise nx.NetworkXNoPath(f"No hay camino entre {source} y {target}")
