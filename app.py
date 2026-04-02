# app.py
"""
DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

Servidor Flask – Proyecto “Rutas Departamento de Bolívar”
Flujo de uso:
1.  /            → carga un CSV con rutas.
2.  /select      → elige origen, destino y algoritmo
3.  /solve       → ejecuta el algoritmo y muestra resultados + mapa

"""
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
import networkx as nx
import folium
from folium.features import RegularPolygonMarker

from utils.graph_loader import load_graphs, MUNICIPIOS_COORDS
from algorithms import ALGORITHMS

BASE_DIR   = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

FLOW_ALGOS = {"ford-fulkerson", "edmonds-karp", "dinic", "push-relabel"}

app = Flask(__name__)
app.secret_key = "bolivar-secret-key"  

# Grafos cargados globalmente
G_DIST      = None      # ponderado por distancia (km)
CURRENT_CSV = None      # ruta del CSV subido
G_RESIDUAL  = None      # último residual (para pintar saturados)


# Rutas Flask
@app.route("/", methods=["GET", "POST"])
def index():
    global G_DIST, CURRENT_CSV

    if request.method == "POST":
        csv_file = request.files.get("csv_file")
        if not csv_file:
            flash("¡Debes seleccionar un archivo CSV!", "danger")
            return redirect(url_for("index"))

        path = UPLOAD_DIR / csv_file.filename
        csv_file.save(path)
        CURRENT_CSV = path

        try:
            G_DIST, _ = load_graphs(path)    
        except Exception as e:
            flash(f"Error al procesar el CSV: {e}", "danger")
            return redirect(url_for("index"))

        flash("CSV cargado correctamente ", "success")
        return redirect(url_for("select"))

    return render_template("index.html")


@app.route("/select", methods=["GET", "POST"])
def select():
    if G_DIST is None:
        flash("Primero carga un CSV válido.", "warning")
        return redirect(url_for("index"))

    municipios = sorted(MUNICIPIOS_COORDS.keys())

    if request.method == "POST":
        origen   = request.form.get("origen")
        destino  = request.form.get("destino")
        algoritmo = request.form.get("algoritmo")

        if origen == destino:
            flash("El nodo origen y destino deben ser distintos.", "danger")
            return redirect(url_for("select"))

        return redirect(url_for("solve",
                                origen=origen,
                                destino=destino,
                                algoritmo=algoritmo))

    return render_template("select.html", municipios=municipios)


@app.route("/solve")
def solve():
    global G_RESIDUAL

    if G_DIST is None:
        flash("Primero carga un CSV válido.", "warning")
        return redirect(url_for("index"))

    origen   = request.args.get("origen")
    destino  = request.args.get("destino")
    algoritmo = request.args.get("algoritmo")

    try:
        resultado, ruta, G_RESIDUAL = ejecutar_algoritmo(origen, destino, algoritmo)
    except nx.NetworkXNoPath:
        flash("No existe ruta entre los nodos seleccionados.", "danger")
        return redirect(url_for("select"))
    except nx.NetworkXUnbounded:
        flash("Ciclo negativo o red sin solución.", "danger")
        return redirect(url_for("select"))
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("select"))

    mapa_archivo = generar_mapa(origen, destino, ruta, resultado)

    return render_template("result.html",
                           origen=origen,
                           destino=destino,
                           algoritmo=algoritmo,
                           resultado=resultado,
                           ruta=ruta,
                           map_file=mapa_archivo)


# Ejecución de algoritmos
def build_capacity_digraph(G_undirected, cap=150):
    DG = nx.DiGraph()
    for u, v in G_undirected.edges():
        DG.add_edge(u, v, capacity=cap)
        DG.add_edge(v, u, capacity=cap)
    return DG

def export_capacity_csv(original_csv, residual, cap=150,
                        output_name="rutas_con_capacidad.csv"):
    df = pd.read_csv(original_csv)
    df["Capacidad"] = cap

    flujo_list = []
    for _, row in df.iterrows():
        u, v = row["Municipio_origen"], row["Municipio_destino"]

        # flujo real en la dirección u → v (si es negativo tomamos 0)
        flujo_uv = residual[u][v]["flow"] if residual.has_edge(u, v) else 0
        flujo_list.append(max(0, flujo_uv))        # ← SOLO positivo

    df["Flujo_usado"] = flujo_list
    out_path = STATIC_DIR / output_name
    df.to_csv(out_path, index=False)
    return out_path.name


def ejecutar_algoritmo(origen: str, destino: str, algoritmo: str):
    """
    Devuelve:
        resultado : dict   (dist_km  ó  max_flow + csv)
        ruta      : list[str]  (solo para caminos más cortos)
        G_residual: DiGraph   (solo para flujo; puede ser None)
    """
    if algoritmo not in ALGORITHMS:
        raise ValueError(f"Algoritmo {algoritmo!r} no soportado todavía.")

    #  caminos más cortos 
    if algoritmo not in FLOW_ALGOS:
        dist_km, ruta = ALGORITHMS[algoritmo](G_DIST, origen, destino)
        return {"dist_km": dist_km}, ruta, None

    #  flujo máximo 
    DG = build_capacity_digraph(G_DIST)
    max_flow, G_res = ALGORITHMS[algoritmo](DG, origen, destino)
    csv_name = export_capacity_csv(CURRENT_CSV, G_res)
    return {"max_flow": max_flow, "csv": csv_name}, [], G_res


# Generar mapa Folium
def generar_mapa(origen: str, destino: str,
                 ruta_nodos: list[str],
                 resultado: dict):
    """
    Folium map:
      • Modo distancias  → etiqueta “km”
      • Modo flujo       → etiqueta “flujo/cap” (sin valores negativos)
      • Una etiqueta por arista, sin duplicados
      • Flechas (3) sólo si hay flujo > 0 y en su sentido real
    """
    import math
    import folium

    try:
        from folium import RegularPolygonMarker         
    except ImportError:
        try:
            from folium.features import RegularPolygonMarker 
        except ImportError:
            from folium.vector_layers import RegularPolygonMarker  

    center = (9.4, -74.8)
    m = folium.Map(location=center, zoom_start=8, tiles="OpenStreetMap")
    folium.LayerControl(collapsed=False).add_to(m)

    is_flow_mode = "max_flow" in resultado
    CAP = 150  # capacidad fija  

    for u, v in G_DIST.edges():     
        lat1, lon1 = G_DIST.nodes[u]["pos"]
        lat2, lon2 = G_DIST.nodes[v]["pos"]

        # modo distancias 
        if not is_flow_mode:
            label = f"{G_DIST[u][v]['km']} km"
            color = "gray"

            folium.PolyLine([(lat1, lon1), (lat2, lon2)],
                            weight=3, color=color, opacity=0.7).add_to(m)
            mid_lat, mid_lon = (lat1 + lat2) / 2, (lon1 + lon2) / 2
            folium.Marker(
                (mid_lat, mid_lon),
                icon=folium.DivIcon(
                    html=f"""<div style="background:rgba(255,255,255,0.8);
                                         white-space:nowrap;
                                         display:inline-block;
                                         padding:1px 4px;
                                         border-radius:4px;
                                         border:1px solid #444;
                                         font-size:9px;">{label}</div>"""
                )
            ).add_to(m)
            continue

        # modo flujo 
        # flujo positivo en cada dirección (si existe el arco residual)
        flow_uv = R_uv = G_RESIDUAL[u][v]["flow"] if G_RESIDUAL.has_edge(u, v) else 0
        flow_vu = R_vu = G_RESIDUAL[v][u]["flow"] if G_RESIDUAL.has_edge(v, u) else 0

        forward_flow = max(flow_uv, 0)
        backward_flow = max(flow_vu, 0)

        if forward_flow > 0:
            flow = forward_flow
            arrow_dir = (lat1, lon1, lat2, lon2)   # u → v
        elif backward_flow > 0:
            flow = backward_flow
            arrow_dir = (lat2, lon2, lat1, lon1)   # v → u
        else:
            flow = 0
            arrow_dir = None                       # sin flechas

        # color
        if flow == 0:
            color = "gray"
        elif flow == CAP:
            color = "red"
        else:
            color = "steelblue"

        # línea + etiqueta
        folium.PolyLine([(lat1, lon1), (lat2, lon2)],
                        weight=3, color=color, opacity=0.7).add_to(m)

        label = f"{flow}/{CAP}"
        mid_lat, mid_lon = (lat1 + lat2) / 2, (lon1 + lon2) / 2
        folium.Marker(
            (mid_lat, mid_lon),
            icon=folium.DivIcon(
                html=f"""<div style="background:rgba(255,255,255,0.8);
                                     white-space:nowrap;
                                     display:inline-block;
                                     padding:1px 4px;
                                     border-radius:4px;
                                     border:1px solid #444;
                                     font-size:9px;">{label}</div>"""
            )
        ).add_to(m)

        # flechas (tres) si hay flujo positivo
        if arrow_dir:
            ay1, ax1, ay2, ax2 = arrow_dir
            angle = math.degrees(math.atan2(ay2 - ay1, ax2 - ax1))
            for frac in (0.25, 0.5, 0.75):
                a_lat = ay1 + frac * (ay2 - ay1)
                a_lon = ax1 + frac * (ax2 - ax1)
                RegularPolygonMarker(
                    location=(a_lat, a_lon),
                    number_of_sides=3,
                    radius=8,
                    rotation=angle + 90,
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=1
                ).add_to(m)

    # nodos 
    for n, (lat, lon) in MUNICIPIOS_COORDS.items():
        folium.CircleMarker(
            (lat, lon),
            radius=15,
            color="black",
            fill=True,
            fill_color=("#1eff00" if n == origen else
                        "#ff0000" if n == destino else "white"),
            fill_opacity=1,
            tooltip=n
        ).add_to(m)

    #  ruta óptima (distancia) 
    if ruta_nodos:
        coords = [G_DIST.nodes[n]["pos"] for n in ruta_nodos]
        folium.PolyLine(coords, weight=5, color="blue",
                        opacity=0.9, tooltip="Ruta óptima").add_to(m)

    #  aristas saturadas (flujo) 
    if is_flow_mode:
        for u, v, d in G_RESIDUAL.edges(data=True):
            if d["capacity"] > 0 and d["flow"] == d["capacity"]:
                lat1, lon1 = G_DIST.nodes[u]["pos"]
                lat2, lon2 = G_DIST.nodes[v]["pos"]
                folium.PolyLine([(lat1, lon1), (lat2, lon2)],
                                weight=4, color="red").add_to(m)

    # Guardar HTML
    map_path = STATIC_DIR / "map.html"
    m.save(map_path)
    return "map.html"

    # Main
if __name__ == "__main__":
    app.run(debug=True)
