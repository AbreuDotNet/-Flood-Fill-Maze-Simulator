# 🐭 Flood Fill Maze Simulator

Simulador animado del algoritmo de **relleno por inundación (BFS)** en un laberinto. Un ratoncito encuentra el camino más corto hasta el centro.

## Requisitos

- Python 3.9+
- Pygame 2.5+

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python main.py
```

## Controles

| Tecla / Acción | Efecto           |
|----------------|------------------|
| `R`            | Nuevo laberinto  |
| `ESC` / `Q`    | Salir            |
| Clic en Reset  | Nuevo laberinto  |

## Fases de la animación

1. **Generación** ⚙️ — El laberinto se construye con Recursive Backtracker (DFS)
2. **Inundación** 🌊 — El BFS se expande desde el centro coloreando celdas con su distancia
3. **Recorrido** 🐭 — El ratón sigue el camino más corto hacia el centro
4. **Victoria** 🏆 — Pantalla de celebración con número de pasos
