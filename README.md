# Proyecto “Rutas Departamento de Bolívar” 

A web application designed to model, analyze, and optimize the road networks of municipalities in the Bolívar department, Colombia. This project leverages advanced graph theory to calculate shortest paths and maximum flow, visualizing complex geospatial data through an interactive interface.

##  Project Overview
Bolívar Rutas solves real-world logistics and routing problems by representing regional road infrastructure as a mathematical graph. A robust backend architecture processes datasets of municipal connections, applying classic computer science algorithms to find optimal travel routes and network capacities. The results are rendered dynamically on an interactive map.

##  Implemented Algorithms
The core of the application features a custom-built algorithmic engine containing:
* **Shortest Path Calculation:** 
  * A* (A-Star) Search
  * Dijkstra's Algorithm
  * Bellman-Ford
  * Floyd-Warshall
  * Johnson's Algorithm
* **Maximum Flow Networks:**
  * Ford-Fulkerson
  * Edmonds-Karp
  * Dinic's Algorithm
  * Push-Relabel

##  Technologies Used
* **Backend:** Python, Flask
* **Data Structures & Analysis:** NetworkX, Pandas
* **Geospatial Visualization:** Folium
* **Frontend:** HTML5, CSS3, JavaScript
* **Data Ingestion:** Dynamic CSV loading via custom `graph_loader.py` utility.

##  How to Run Locally

**Prerequisites:**
* Python ≥ 3.9
* pip

**1. Install the required libraries:**
```bash
pip install -r requirements.txt
```

**2. Start the application:**
```bash
python app.py
```

*Flask will display something like:*
`Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)`

Open your browser and navigate to the provided local address to interact with the map and routing engine.
