# Búsqueda y análisis de productos de Amazon con MCP

Servidor MCP por Streamable HTTP (`http://127.0.0.1:8000/mcp`) para buscar y
analizar **600 productos y 6 992 reseñas** de Amazon Reviews 2023 · Electronics
(selección proporcionada en `datasets/`). Tres herramientas:

| Herramienta | Qué hace |
|---|---|
| `search_products(query, top_k=5)` | Productos más cercanos a la consulta por similitud coseno (catálogo + reseñas). |
| `analyze_product(product_id)` | Cantidad de reseñas, conteos y proporciones de 1 a 5 estrellas, media y mediana. |
| `compare_products(product_ids)` | Resumen de cada producto y diferencia de media respecto al primero. |

## Estructura

```text
├── server.py          # servidor y las tres herramientas
├── client.py          # llamadas de demostración
├── main.py            # ejecuta el cliente
├── config.json        # modelo, tamaño de lote y dispositivo
├── support/
│   ├── data.py        # lectura de datasets, textos de catálogo, IDs y valoraciones
│   ├── settings.py    # carga y validación de config.json (Pydantic)
│   ├── encoder.py     # modelo, codificación y vectores de producto
│   └── analysis.py    # ranking por similitud y estadísticas de valoraciones
└── datasets/          # products.jsonl.gz y reviews.jsonl.gz
```

## Cómo funciona

- **Vector de producto:** codificación del catálogo (título + características +
  descripción) y promedio normalizado de los vectores de sus reseñas, combinados
  al **50 % cada uno** y normalizados. Matriz de forma `(600, 384)`, con
  `product_ids` en el mismo orden.
- **Modelo:** `sentence-transformers/all-MiniLM-L6-v2`, el mismo para catálogo,
  reseñas y consultas, con `normalize_embeddings=True`; así la similitud coseno es
  un producto escalar: `(600, 384) @ (384,)` → `(600,)`, y `torch.topk` elige los
  mejores.
- **Preparación:** los datos y los vectores se calculan **una vez al iniciar el
  servidor** (unos 90 segundos en CPU). No se guardan vectores en disco, no hay
  nada que regenerar. No se necesita ejecutar ninguna notebook.
- **Estadísticas:** NumPy, sobre las reseñas seleccionadas (5 a 30 por producto).

## Comandos

Requiere [uv](https://docs.astral.sh/uv/). La primera vez se descarga el modelo
(unos 90 MB) y queda en la caché local.

```bash
uv sync --locked                                              # crea .venv desde uv.lock
uv run --locked python server.py                              # terminal 1: servidor
uv run --locked python main.py                                # terminal 2: cliente
uv run --locked mypy --strict server.py client.py main.py support   # tipos
```

El servidor está listo cuando la terminal 1 deja de mostrar la carga del modelo
y el puerto 8000 acepta conexiones. Resultado de `mypy --strict`:
`Success: no issues found in 8 source files`.

## Entradas inválidas

| Llamada | Resultado |
|---|---|
| `top_k` fuera de 1 a 20 (por ejemplo `0`) | Error: `top_k must be an integer between 1 and 20`. |
| `top_k` que no es entero (`2.5`, `"3"`, `true`) o consulta que no es texto | Error de validación de tipos; no se convierte en silencio. |
| Consulta o ID en blanco | Error: `query must not be empty` / `product_id must not be empty`. |
| `compare_products` con menos de dos IDs o IDs repetidos | Error: `Provide at least two product IDs` / `Product IDs must be different`. |
| Producto desconocido | Sin error: conteo cero, conteos y proporciones en cero, `mean` y `median` en `null`; en una comparación, `mean_difference_from_first` también es `null`. |

Una llamada inválida no impide la siguiente: en la demostración, `top_k=0`
produce un error y la búsqueda siguiente se ejecuta con normalidad en la misma
conexión.

## Dos consultas de dominio

**1. Catálogo: `"A portable waterproof Bluetooth speaker"` (`top_k=3`)**

| Producto | Similitud | Reseñas |
|---|---:|---:|
| Altec Lansing Mini H2O (`B0B786PFYJ`) | 0.794 | 11 |
| EDUPLINK Waterproof Portable Bluetooth Speaker (`B0BNY1L4JP`) | 0.790 | 13 |
| Bose SoundLink Micro (`B09WWG19YS`) | 0.758 | 27 |

Seguida de `compare_products(["B0BCTJMN63", "B09MMWM2Y8"])`: JBL Charge 5 (7
reseñas, media 4.57, mediana 5) frente a JBL Flip 5 (20 reseñas, media 4.35,
mediana 5), con una diferencia de −0.22 respecto al primero.

*Interpretación:* los tres primeros resultados son bocinas Bluetooth resistentes al
agua, es decir, la búsqueda recupera por el significado de la consulta. Entre las
dos JBL, la media del Flip 5 es algo menor, pero la mediana es la misma (5 estrellas)
y el Charge 5 solo tiene 7 reseñas seleccionadas: con tan pocas, una diferencia de
0.22 estrellas no permite afirmar que un producto sea mejor que el otro.

**2. Experiencia: `"Comfortable headphones with good sound"` (`top_k=2`)**

| Producto | Similitud | Reseñas |
|---|---:|---:|
| Sony MDR7506 Professional Large Diaphragm Headphone (`B07CQMZVZ6`) | 0.729 | 30 |
| OneOdio Over Ear Headphone (`B091K4WYD1`) | 0.717 | 30 |

*Interpretación:* ambos son audífonos y las dos tienen la muestra máxima de
reseñas (30), por lo que sus estadísticas tienen más respaldo que las de un
producto con 5.

**Limitaciones**

- Las estadísticas describen **solo las reseñas seleccionadas** (5 a 30 por
  producto), no todas las valoraciones de Amazon ni la popularidad del producto.
- La puntuación de similitud no es una probabilidad ni mide la calidad del
  producto. La búsqueda devuelve siempre los más cercanos, aunque la consulta sea
  poco relevante.
- El modelo está orientado a inglés y trunca los textos de más de 256 tokens, por
  eso las consultas se escriben en inglés.
