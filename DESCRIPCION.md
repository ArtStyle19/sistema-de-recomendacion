# Sistema de Recomendacion Colaborativa

## Descripcion General

Sistema full-stack de recomendaciones colaborativas para peliculas, que implementa los tres enfoques fundamentales del filtrado colaborativo: **basado en memoria (usuario-usuario e item-item)** y **basado en modelo (factorizacion matricial)**. Utiliza el dataset real **MovieLens ml-latest-small** (100,836 ratings, 9,742 peliculas, 610 usuarios) y esta construido con FastAPI (Python) en el backend y Next.js (React/TypeScript) con shadcn/ui en el frontend.

El sistema no depende de librerias externas de recomendacion (como scikit-surprise). Todos los algoritmos — similitud coseno ajustada, SGD para factorizacion matricial, metricas RMSE/MAE — estan implementados desde cero con NumPy y Python puro, lo que permite total transparencia y control sobre cada paso del proceso de recomendacion.

---

## Dataset: MovieLens ml-latest-small

El conjunto de datos utilizado es **MovieLens ml-latest-small**, un benchmark estandar en sistemas de recomendacion recolectado por GroupLens Research en la Universidad de Minnesota. Contiene calificaciones reales de usuarios reales.

| Metrica | Valor |
|---------|-------|
| Calificaciones totales | 100,836 |
| Peliculas | 9,742 |
| Usuarios | 610 |
| Tags (etiquetas) | 3,683 |
| Escala de calificacion | 0.5 – 5.0 estrellas (incrementos de 0.5) |
| Rango de fechas | 29 marzo 1996 – 24 septiembre 2018 |
| Densidad de la matriz | 1.70% (matriz usuario-pelicula extremadamente dispersa) |
| Generos unicos | 20 (Action, Comedy, Drama, Sci-Fi, etc.) |

**Archivos utilizados:**
- `ratings.csv` — calificaciones: `userId, movieId, rating, timestamp`
- `movies.csv` — catalogo de peliculas: `movieId, title, genres` (generos separados por `|`)
- `tags.csv` — etiquetas generadas por usuarios (opcional)
- `links.csv` — enlaces a IMDb y TMDB (opcional)

Solo `ratings.csv` y `movies.csv` son obligatorios. El backend valida la existencia y estructura de columnas al iniciar, emitiendo un error claro (`DatasetError`) si los archivos faltan o estan mal formados.

---

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────┐
│  Frontend (Next.js + React + shadcn/ui)             │
│  app.guillermo.pe → localhost:3000                  │
│                                                       │
│  ┌──────────┐  ┌──────────────────────────────────┐ │
│  │ Sidebar  │  │  Dashboard (8 secciones)          │ │
│  │ fijo     │  │  • Hero / Inicio                  │ │
│  │ 256px    │  │  • Dataset (metricas)             │ │
│  │          │  │  • Panel de Control               │ │
│  │ 8 secc.  │  │  • Usuario-Usuario (memoria)      │ │
│  │ navegac. │  │  • Item-Item (memoria)            │ │
│  │          │  │  • Modelo SVD (factorizacion)     │ │
│  │          │  │  • Similitud (busqueda)            │ │
│  │          │  │  • Comparacion (3 metodos)         │ │
│  └──────────┘  └──────────────────────────────────┘ │
└───────────────────────┬─────────────────────────────┘
                        │ HTTP JSON
                        ▼
┌─────────────────────────────────────────────────────┐
│  Backend (FastAPI + NumPy + Pandas)                  │
│  api.guillermo.pe → localhost:8000                  │
│                                                       │
│  ┌─────────────────────────────────────────────────┐ │
│  │  13 endpoints REST                              │ │
│  │  GET  /health                                   │ │
│  │  GET  /dataset/summary                          │ │
│  │  GET  /users, /users/{id}/ratings               │ │
│  │  GET  /movies/search, /movies/{id},             │ │
│  │       /movies/{id}/similar                      │ │
│  │  GET  /recommendations/memory/user-user/{id}    │ │
│  │  GET  /recommendations/memory/item-item/{id}    │ │
│  │  GET  /recommendations/model/{id}               │ │
│  │  POST /model/train                              │ │
│  │  GET  /model/status, /model/metrics             │ │
│  │  GET  /comparison/{id}                          │ │
│  └───────────────────────┬─────────────────────────┘ │
│                          │                            │
│  ┌───────────────────────┼─────────────────────────┐ │
│  │  RecommendationService (singleton)              │ │
│  │                                                  │ │
│  │  ┌──────────────────┐ ┌───────────────────────┐ │ │
│  │  │ MovieLensData     │ │ MemoryRecommender     │ │ │
│  │  │ • carga CSVs      │ │ • user-user           │ │ │
│  │  │ • indices         │ │ • item-item           │ │ │
│  │  │ • promedios       │ │ • similitud coseno    │ │ │
│  │  └──────────────────┘ └───────────────────────┘ │ │
│  │  ┌──────────────────────────────────────────────┐ │ │
│  │  │ MatrixFactorizationRecommender              │ │ │
│  │  │ • SGD con L2 regularization                 │ │ │
│  │  │ • factores latentes + sesgos                │ │ │
│  │  │ • RMSE / MAE sobre test set                 │ │ │
│  │  └──────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────┘
```

---

## Algoritmos de Recomendacion Colaborativa

El sistema implementa **filtrado colaborativo** en sus tres variantes principales. El filtrado colaborativo se basa en la premisa de que usuarios con gustos similares en el pasado tendran gustos similares en el futuro, y que peliculas calificadas de forma similar por los mismos usuarios son parecidas entre si.

### 1. Basado en Memoria: Usuario-Usuario

**Principio:** "Recomienda a un usuario peliculas que gustaron a otros usuarios con gustos similares."

Este enfoque busca usuarios "vecinos" cuyos patrones de calificacion se parezcan a los del usuario objetivo. Una vez identificados los vecinos, se ponderan sus calificaciones para predecir que peliculas le gustarian al usuario.

**Algoritmo paso a paso:**

1. **Similitud entre usuarios:** Se calcula la similitud coseno ajustada entre el usuario objetivo y cada candidato que comparta al menos 3 peliculas en comun. Para hacer el calculo mas robusto, se centran las calificaciones restando el promedio de cada usuario (eliminando asi el sesgo personal de calificar siempre alto o siempre bajo):

   ```
   sim(u, v) = coseno(r_centradas_u, r_centradas_v)
   donde r_centrada = rating - promedio_del_usuario
   ```

   Esto es superior a la similitud coseno simple porque corrige las diferencias en la escala personal de cada usuario.

2. **Seleccion de vecinos:** Se ordenan los usuarios por similitud decreciente y se seleccionan los 24 mas similares con similitud positiva.

3. **Prediccion de rating:** Para cada pelicula que los vecinos calificaron pero el usuario objetivo no ha visto:

   ```
   prediccion = promedio_usuario + Σ(similitud × (rating_vecino - promedio_vecino))
                                      ─────────────────────────────────────────────
                                             Σ |similitud|
   ```

   El numerador pondera la desviacion del vecino respecto a su propio promedio por la similitud con el usuario objetivo. El denominador normaliza por la suma de similitudes absolutas. Cuantos mas vecinos hayan calificado una pelicula, mas robusta es la prediccion (metrica de "soporte").

4. **Ranking final:** Las recomendaciones se ordenan por score predicho, soporte (cantidad de vecinos que la respaldan) y rating promedio de la pelicula.

**Fortalezas:**
- Explicable: se puede decir "te recomendamos esto porque al Usuario 42 y al Usuario 108, que tienen gustos muy similares a los tuyos, les encanto"
- No requiere entrenamiento previo
- Se adapta rapidamente a nuevas calificaciones

**Limitaciones:**
- Escalabilidad O(n²) con el numero de usuarios
- Problema de "arranque en frio" para usuarios nuevos con pocas calificaciones

---

### 2. Basado en Memoria: Item-Item

**Principio:** "Recomienda peliculas similares a las que el usuario ya califico positivamente."

En lugar de comparar usuarios entre si, este enfoque compara peliculas entre si. Identifica las peliculas "semilla" que el usuario califico con 4+ estrellas, busca peliculas similares a esas semillas, y las pondera por el rating real del usuario.

**Algoritmo paso a paso:**

1. **Similitud entre items:** Igual que en usuario-usuario, se usa similitud coseno ajustada, pero ahora centrando respecto al promedio de cada usuario que califico ambos items:

   ```
   sim(i, j) = coseno(r_centradas_i, r_centradas_j)
   ```

   El calculo se almacena en un cache en memoria para acelerar consultas repetidas, ya que la similitud entre peliculas no cambia frecuentemente.

2. **Seleccion de semillas:** Se toman las peliculas que el usuario califico con 4.0+ estrellas (sus favoritas). Si no tiene ninguna con rating tan alto, se usan sus peliculas mejor calificadas.

3. **Generacion de candidatos:** Para cada semilla, se buscan peliculas que otros usuarios que calificaron la semilla tambien calificaron (co-ocurrencia), filtrando aquellas con rating promedio ≥ 3.5.

4. **Prediccion de score:**

   ```
   score = Σ(similitud × rating_semilla)
           ─────────────────────────────
               Σ |similitud|
   ```

   Se suman las contribuciones de todas las semillas ponderadas por la similitud item-item. Asi, si "Toy Story" es muy similar a "Buscando a Nemo" (similitud 0.89) y el usuario califico "Toy Story" con 5.0, "Buscando a Nemo" recibe un score alto.

5. **Ranking final:** Se ordenan los candidatos por score decreciente.

**Fortalezas:**
- Mas estable que usuario-usuario (las similitudes entre peliculas cambian menos que las similitudes entre usuarios)
- La similitud entre items puede pre-calcularse y cachearse
- Las recomendaciones son muy interpretables: "como te gusto X, probablemente te guste Y"

**Limitaciones:**
- Depende de tener suficientes calificaciones por pelicula para calcular similitudes confiables
- Menor serendipia (tiende a recomendar items del mismo genero/estilo)

---

### 3. Basado en Modelo: Factorizacion Matricial (SVD)

**Principio:** "Aprende representaciones latentes de usuarios y peliculas que expliquen las calificaciones observadas."

Mientras los metodos de memoria operan directamente sobre los datos, el enfoque basado en modelo construye una representacion matematica compacta del espacio de preferencias. La factorizacion matricial descompone la matriz de calificaciones (usuarios × peliculas, mayormente vacia) en el producto de dos matrices densas de baja dimensionalidad: una para usuarios y otra para peliculas, en un espacio de factores latentes.

**El modelo:**

```
prediccion(u, i) = media_global + sesgo_u + sesgo_i + factores_u · factores_i
```

- **media_global:** El rating promedio de todas las calificaciones del dataset (~3.5)
- **sesgo_u:** Que tanto califica por encima o debajo del promedio el usuario u (ej. un usuario exigente tendra sesgo negativo)
- **sesgo_i:** Que tanto es calificada por encima o debajo del promedio la pelicula i (ej. "El Padrino" tendra sesgo positivo alto)
- **factores_u · factores_i:** Producto punto entre los vectores de factores latentes del usuario y la pelicula. Captura las preferencias "ocultas" que no se explican solo por sesgos — por ejemplo, gusto por el cine noir, preferencia por finales felices, o cualquier patron que emerja de los datos.

El numero de factores latentes (configurable, por defecto 32) determina cuantos "gustos ocultos" puede capturar el modelo. Mas factores permiten representar preferencias mas complejas pero requieren mas datos y pueden sobreajustar.

**Entrenamiento con SGD (Descenso de Gradiente Estocastico):**

El proceso de aprendizaje optimiza los parametros (sesgos y factores) para minimizar el error entre las predicciones y las calificaciones reales:

1. **Division de datos:** 80% de las calificaciones se usan para entrenar, 20% se reservan para evaluar (test set). La division es aleatoria pero reproducible gracias a una semilla fija (`random_state=42`).

2. **Inicializacion:** Los sesgos comienzan en cero. Los factores se inicializan aleatoriamente con distribucion normal de media 0 y desviacion 0.08 (valores pequenos para empezar cerca del optimo).

3. **Optimizacion iterativa:** Durante 15 epocas (configurable), para cada calificacion del conjunto de entrenamiento:
   - Se calcula la prediccion actual del modelo
   - Se calcula el error: `error = rating_real - prediccion`
   - Se actualizan los parametros en direccion opuesta al gradiente del error, con regularizacion L2 para evitar sobreajuste:

   ```
   sesgo_u += learning_rate × (error - reg × sesgo_u)
   sesgo_i += learning_rate × (error - reg × sesgo_i)
   factores_u += learning_rate × (error × factores_i - reg × factores_u)
   factores_i += learning_rate × (error × factores_u - reg × factores_i)
   ```

   La regularizacion L2 penaliza parametros grandes, forzando al modelo a mantener representaciones simples y generalizables. Sin regularizacion, el modelo memorizaria las calificaciones de entrenamiento y fallaria en predecir nuevas.

4. **Evaluacion:** Tras cada epoca se calculan las metricas de error sobre el test set (datos no vistos durante el entrenamiento):

   - **RMSE (Root Mean Squared Error):** Raiz cuadrada del error cuadratico medio. Penaliza fuertemente los errores grandes. Valor tipico en MovieLens con factorizacion matricial: ~0.90-0.95.

   - **MAE (Mean Absolute Error):** Promedio de errores absolutos. Mas interpretable: indica en promedio cuantas estrellas se equivoca el modelo. Valor tipico: ~0.70-0.75.

5. **Generacion de recomendaciones:** Para un usuario objetivo, el modelo predice el rating de todas las peliculas que no ha visto y retorna las de mayor puntuacion.

**Hiperparametros configurables desde el frontend:**

| Parametro | Default | Descripcion |
|-----------|---------|-------------|
| n_factors | 32 | Dimension del espacio latente |
| n_epochs | 15 | Iteraciones de SGD sobre los datos |
| learning_rate | 0.01 | Tasa de aprendizaje |
| regularization | 0.05 | Penalizacion L2 |
| test_size | 0.2 | Proporcion de datos para evaluacion |
| random_state | 42 | Semilla aleatoria para reproducibilidad |

**Fortalezas:**
- Maneja naturalmente la dispersion de la matriz (no requiere que todos los pares usuario-pelicula tengan calificacion)
- Descubre patrones latentes no obvios (factores ocultos)
- Generaliza mejor que los metodos de memoria, especialmente para usuarios con pocas calificaciones
- Evaluacion cuantitativa via RMSE/MAE permite comparar configuraciones objetivamente

**Limitaciones:**
- Requiere entrenamiento previo (no es inmediato)
- Menos explicable: los factores latentes no tienen interpretacion humana directa (son vectores abstractos)
- Mayor costo computacional durante el entrenamiento (aunque la prediccion es muy rapida)

---

## Panel de Control y Dashboard

El frontend es un **dashboard interactivo de una sola pagina** construido con Next.js 15, React 19, TypeScript, Tailwind CSS y componentes shadcn/ui. Disenado con estetica glassmorphism (vidrio esmerilado translucido sobre fondo deep indigo con orbes de color) y sidebar de navegacion fija.

### Secciones del Dashboard

**1. Hero / Inicio**
- Indicador de conexion a la API (verde = conectada)
- Estado del modelo (entrenado / sin entrenar)
- Badges de tecnologias y metodos implementados
- Descripcion general del sistema

**2. Dataset**
- 5 tarjetas metricas: total de ratings, peliculas, usuarios, densidad de la matriz, y rating promedio
- Nube de generos con todos los generos del catalogo

**3. Panel de Control**
- Selector de usuario con estadisticas (ratings realizados, promedio de calificacion)
- Panel de entrenamiento del modelo: hiperparametros, boton de entrenar/re-entrenar
- Metricas post-entrenamiento: RMSE, MAE, tiempo de entrenamiento, barra de calidad

**4. Usuario-Usuario (Memoria)**
- Tabla de calificaciones del usuario seleccionado
- Lista de vecinos similares con similitud y cantidad de peliculas en comun
- Tabla de recomendaciones generadas con score predicho, rating promedio, soporte y explicacion

**5. Item-Item (Memoria)**
- Lista de peliculas semilla (las mejor calificadas por el usuario)
- Tabla de recomendaciones item-item con score, soporte y explicacion

**6. Modelo SVD (Factorizacion Matricial)**
- Si no entrenado: tarjeta con instrucciones para entrenar
- Si entrenado: tabla de recomendaciones con RMSE/MAE en la descripcion

**7. Busqueda de Peliculas Similares**
- Campo de busqueda en tiempo real sobre las 9,742 peliculas del catalogo
- Resultados clickeables que muestran titulo, generos, cantidad de ratings y promedio
- Al seleccionar una pelicula: tabla de peliculas similares por similitud coseno item-item

**8. Comparacion de Enfoques**
- Grid de 3 columnas lado a lado: Usuario-Usuario, Item-Item, Factorizacion Matricial
- Cada columna muestra las top 4 recomendaciones de su respectivo metodo
- Permite comparar visualmente que peliculas sugiere cada enfoque y como difieren

### Diseno Visual

- **Tema oscuro:** Fondo deep indigo `#0a0820` con textura de ruido sutil
- **Glassmorphism:** Las tarjetas usan `backdrop-filter: blur(28px)` con bordes translucidos, creando un efecto de vidrio que revela los orbes de color detras
- **Orbes decorativos:** Circulos grandes con blur extremo en colores violeta, ambar y cyan posicionados detras de las secciones clave
- **Sidebar fijo de navegacion:** 256px con 8 items, indicador de seccion activa con brillo violeta, footer con stack tecnologico
- **Responsive:** Sidebar colapsable en mobile con boton hamburguesa; grid adaptable de 1/2/3/5 columnas segun viewport
- **Tipografia:** Fira Sans para headings y cuerpo, Fira Code para numeros tabulares y monoespaciado

---

## Stack Tecnologico

### Backend
| Tecnologia | Version | Proposito |
|-----------|---------|-----------|
| Python | 3.12 | Lenguaje principal |
| FastAPI | 0.115 | Framework REST |
| Uvicorn | 0.34 | Servidor ASGI |
| NumPy | 2.2 | Operaciones matriciales, SGD |
| Pandas | 2.2 | Carga y manipulacion de CSVs |
| Pydantic | 2.10 | Validacion de datos y schemas |

### Frontend
| Tecnologia | Version | Proposito |
|-----------|---------|-----------|
| Next.js | 15.1 | Framework React con SSR |
| React | 19 | UI declarativa |
| TypeScript | 5.7 | Tipado estatico |
| Tailwind CSS | 3.4 | Estilos utilitarios |
| shadcn/ui | — | Componentes accesibles (Radix UI) |
| lucide-react | 0.468 | Iconografia |

### Dataset
| Recurso | Descripcion |
|---------|-------------|
| MovieLens ml-latest-small | 100,836 ratings, 9,742 peliculas, 610 usuarios |
| GroupLens Research | University of Minnesota |

---

## API REST — Endpoints

### Salud y Estado
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| `GET` | `/health` | Estado de la API, dataset cargado, modelo entrenado |

### Dataset
| Metodo | Ruta | Parametros | Descripcion |
|--------|------|------------|-------------|
| `GET` | `/dataset/summary` | — | Estadisticas globales del dataset |
| `GET` | `/users` | — | Lista de usuarios con conteo y promedio de ratings |
| `GET` | `/users/{id}/ratings` | `limit` | Calificaciones de un usuario |
| `GET` | `/movies/search` | `q`, `limit` | Busqueda de peliculas por titulo |
| `GET` | `/movies/{id}` | — | Detalle de una pelicula |
| `GET` | `/movies/{id}/similar` | `top_n`, `min_overlap` | Peliculas similares por item-item |

### Recomendaciones (Memoria)
| Metodo | Ruta | Parametros | Descripcion |
|--------|------|------------|-------------|
| `GET` | `/recommendations/memory/user-user/{id}` | `top_n`, `neighbors`, `min_overlap` | Recomendaciones usuario-usuario |
| `GET` | `/recommendations/memory/item-item/{id}` | `top_n`, `seeds`, `min_overlap` | Recomendaciones item-item |

### Modelo (Factorizacion Matricial)
| Metodo | Ruta | Body / Parametros | Descripcion |
|--------|------|-------------------|-------------|
| `POST` | `/model/train` | `ModelTrainRequest` | Entrenar el modelo SVD |
| `GET` | `/model/status` | — | Estado del modelo (entrenado/entrenando) |
| `GET` | `/model/metrics` | — | Metricas RMSE, MAE y parametros |
| `GET` | `/recommendations/model/{id}` | `top_n` | Recomendaciones del modelo |

### Comparacion
| Metodo | Ruta | Parametros | Descripcion |
|--------|------|------------|-------------|
| `GET` | `/comparison/{id}` | `top_n` | Comparativa de los 3 metodos para un usuario |

---

## Instalacion y Ejecucion

### Requisitos
- Python 3.12+
- Node.js 20+
- npm 10+

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

La API estara disponible en `http://localhost:8000`. La documentacion Swagger se encuentra en `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

El dashboard estara disponible en `http://localhost:3000`.

### Variables de entorno

**Frontend** (`.env.local`):
```
NEXT_PUBLIC_API_URL=http://localhost:8000    # Desarrollo local
# NEXT_PUBLIC_API_URL=https://api.guillermo.pe   # Produccion con tunel
```

**Backend** (variable de entorno opcional):
```
DATASET_DIR=/ruta/personalizada/al/dataset
```
