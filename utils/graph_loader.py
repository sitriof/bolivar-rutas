# utils/graph_loader.py 
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Carga el CSV de rutas y construye dos grafos:
- G_DIST  : ponderado por distancia (km)
- G_TIME  : ponderado por tiempo (min)

Cada nodo lleva el atributo 'pos' = (lat, lon) para que Folium
pueda ubicarlo sobre el mapa.

Retorna: (G_DIST, G_TIME)

Para funcionar requiere que MUNICIPIOS_COORDS tenga la lat/lon
de los 46 municipios del departamento de Bolívar.
"""

from __future__ import annotations

import unicodedata
import warnings
from pathlib import Path

import pandas as pd
import networkx as nx


# 1. Diccionario con las coordenadas (lat, lon) de los 46 municipios

MUNICIPIOS_COORDS = {
    "Achí": (8.5685, -74.5553),
    "Altos del Rosario": (8.7923, -74.1635),
    "Arenal": (8.4591, -73.9410),
    "Arjona": (10.2524, -75.3475),
    "Arroyohondo": (10.2534, -75.0197),
    "Barranco de Loba": (8.9460, -74.1070),
    "Calamar": (10.2461, -74.9152),
    "Cantagallo": (7.3790, -73.9162),
    "Cartagena de Indias": (10.4050, -75.4993),
    "Cicuco": (9.2769, -74.6417),
    "Clemencia": (10.5690, -75.3257),
    "Córdoba": (9.5868, -74.8271),
    "El Carmen de Bolivar": (9.7183, -75.1211),
    "El Guamo": (10.0310, -74.9764),
    "El Peñón": (8.9896, -73.9500),
    "Hatillo de Loba": (8.9567, -74.0783),
    "Magangué": (9.2412, -74.7527),
    "Mahates": (10.2347, -75.1906),
    "Margarita": (9.1607, -74.2851),
    "María La Baja": (9.9835, -75.3028),
    "Montecristo": (8.2949, -74.4747),
    "Morales": (8.2752, -73.8686),
    "Norosí": (8.5278, -74.0378),
    "Pinillos": (8.9151, -74.4625),
    "Regidor": (8.6657, -73.8221),
    "Río Viejo": (8.5879, -73.8403),
    "San Cristóbal": (10.3954, -75.0657),
    "San Estanislao": (10.3988, -75.1497),
    "San Fernando": (9.2207, -74.3347),
    "San Jacinto": (9.8294, -75.1231),
    "San Jacinto del Cauca": (8.2390, -74.7102),
    "San Juan Nepomuceno": (9.9513, -75.0841),
    "San Martín de Loba": (8.9393, -74.0395),
    "San Pablo": (7.4779, -73.9243),
    "Santa Catalina": (10.6048, -75.2888),
    "Santa Cruz de Mompox": (9.2402, -74.4256),
    "Santa Rosa": (10.4456, -75.3689),
    "Santa Rosa del Sur": (7.9631, -74.0512),
    "Simití": (7.9570, -73.9466),
    "Soplaviento": (10.3902, -75.1399),
    "Talaigua Nuevo": (9.3035, -74.5680),
    "Tiquisio": (8.5556, -74.2647),
    "Turbaco": (10.3319, -75.4152),
    "Turbana": (10.2731, -75.4431),
    "Villanueva": (10.4443, -75.2749),
    "Zambrano": (9.7447, -74.8161),
}

# 2. Función principal
def _normalize(name: str) -> str:
    """
    Quita tildes, convierte a minúsculas y recorta espacios
    para poder comparar nombres de forma robusta.
    """
    # Elimina acentos/diacríticos
    nfkd = unicodedata.normalize("NFD", name)
    no_accents = "".join(ch for ch in nfkd if unicodedata.category(ch) != "Mn")
    return no_accents.casefold().strip()

# Mapeo normalizado → nombre oficial
_NORMALIZED_COORDS = {_normalize(n): n for n in MUNICIPIOS_COORDS}


def load_graphs(csv_path: str | Path) -> tuple[nx.Graph, nx.Graph]:
    """
    Lee el .csv (Municipio_origen,Municipio_destino,Distancia_km,Tiempo_min)
    y devuelve dos grafos no dirigidos:

      - G_DIST  con peso 'km'
      - G_TIME  con peso 'min'

    Si un municipio del CSV no está en MUNICIPIOS_COORDS,
    se añade igual al grafo (sin atributo 'pos') y se emite
    una advertencia.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(csv_path)

    # Leer CSV
    df = pd.read_csv(csv_path)

    required_cols = {"Municipio_origen", "Municipio_destino", "Distancia_km", "Tiempo_min"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"El CSV debe contener las columnas: {', '.join(required_cols)}")

    # Crear grafos
    G_dist = nx.Graph()
    G_time = nx.Graph()

    # Añadir nodos con coordenadas conocidas
    for municipio, (lat, lon) in MUNICIPIOS_COORDS.items():
        for G in (G_dist, G_time):
            G.add_node(municipio, pos=(lat, lon))

    # Rellenar aristas
    for _, row in df.iterrows():
        #  Normalizar nombres 
        raw_u, raw_v = row["Municipio_origen"], row["Municipio_destino"]
        u_key, v_key = _normalize(raw_u), _normalize(raw_v)

        u = _NORMALIZED_COORDS.get(u_key, raw_u)  # usa el oficial, o deja el crudo
        v = _NORMALIZED_COORDS.get(v_key, raw_v)

        #  Registrar advertencias si faltan coordenadas 
        for raw, norm, node in [(raw_u, u_key, u), (raw_v, v_key, v)]:
            if norm not in _NORMALIZED_COORDS and node not in MUNICIPIOS_COORDS:
                warnings.warn(
                    f"Coordenadas desconocidas para '{raw}'. "
                    "Se añadió al grafo sin atributo 'pos'.",
                    stacklevel=2,
                )

        #  Pesos 
        dist_km = float(row["Distancia_km"])
        tiempo_min = float(row["Tiempo_min"])

        #  Añadir nodos inexistentes (si los hay) 
        for G in (G_dist, G_time):
            if u not in G:
                G.add_node(u)  # sin 'pos'
            if v not in G:
                G.add_node(v)

        #  Añadir aristas 
        G_dist.add_edge(u, v, km=dist_km)
        G_time.add_edge(u, v, min=tiempo_min)

    return G_dist, G_time
