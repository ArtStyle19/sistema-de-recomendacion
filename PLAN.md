# Plan de Implementacion del Sistema de Recomendacion

## Objetivo

Construir una aplicacion totalmente funcional para demostrar un sistema de recomendacion colaborativa de peliculas usando el dataset real MovieLens ubicado en `dataset/`. La aplicacion debe implementar los enfoques requeridos del proyecto:

- Recomendacion colaborativa basada en memoria usuario-usuario.
- Recomendacion colaborativa basada en memoria item-item.
- Recomendacion colaborativa basada en modelo mediante factorizacion matricial.
- Evaluacion predictiva con RMSE y MAE.
- Comparacion visual entre los enfoques.

No se usara dataset demo ni fallback artificial. El sistema debe cargar los archivos reales descargados.

## Stack Tecnologico

### Backend

- FastAPI
- Python 3.11+
- Pandas
- NumPy
- Pydantic
- Uvicorn

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- shadcn/ui
- lucide-react

## Dataset

Archivos esperados:

```txt
dataset/
  ratings.csv
  movies.csv
  tags.csv
  links.csv
```

Archivos obligatorios:

- `ratings.csv`
- `movies.csv`

Archivos opcionales:

- `tags.csv`
- `links.csv`

El backend debe validar columnas y fallar con un mensaje claro si los archivos obligatorios no existen o no contienen las columnas necesarias.

## Estructura del Proyecto

```txt
task_2/
  PLAN.md
  README.md
  dataset/
    ratings.csv
    movies.csv
    tags.csv
    links.csv

  backend/
    app/
      main.py
      config.py
      schemas.py
      dataset_loader.py
      memory_recommender.py
      model_recommender.py
      services.py
    requirements.txt
    README.md

  frontend/
    app/
      layout.tsx
      page.tsx
      globals.css
    components/
      app-dashboard.tsx
      comparison-panel.tsx
      dataset-overview.tsx
      memory-item-panel.tsx
      memory-user-panel.tsx
      model-panel.tsx
      movie-search-panel.tsx
      recommendation-card.tsx
      training-panel.tsx
      user-ratings-panel.tsx
      ui/
    lib/
      api.ts
      types.ts
      utils.ts
    package.json
```

## Backend FastAPI

### Endpoints

```txt
GET  /health
GET  /dataset/summary
GET  /users
GET  /users/{user_id}/ratings
GET  /movies/search?q=
GET  /movies/{movie_id}
GET  /movies/{movie_id}/similar

GET  /recommendations/memory/user-user/{user_id}
GET  /recommendations/memory/item-item/{user_id}

POST /model/train
GET  /model/status
GET  /model/metrics
GET  /recommendations/model/{user_id}

GET  /comparison/{user_id}
```

### Carga de Datos

- Cargar `ratings.csv` y `movies.csv` al iniciar el servicio.
- Normalizar generos como lista separada por `|`.
- Crear indices de usuarios y peliculas para calculos rapidos.
- Conservar los datos originales para respuestas API.

### Recomendacion Basada en Memoria Usuario-Usuario

Flujo:

1. Seleccionar usuario objetivo.
2. Obtener sus peliculas calificadas.
3. Buscar usuarios que comparten peliculas calificadas con el usuario objetivo.
4. Calcular similitud coseno sobre ratings centrados por media del usuario.
5. Seleccionar los vecinos mas parecidos.
6. Tomar peliculas que los vecinos calificaron y el usuario objetivo no vio.
7. Calcular score ponderado por similitud.
8. Retornar Top-N recomendaciones y vecinos usados.

### Recomendacion Basada en Memoria Item-Item

Flujo:

1. Seleccionar usuario objetivo.
2. Obtener peliculas calificadas positivamente por el usuario.
3. Para cada pelicula semilla, buscar candidatos no vistos por el usuario.
4. Calcular similitud coseno entre vectores de ratings centrados de peliculas.
5. Ponderar similitud por rating del usuario.
6. Agrupar scores por pelicula candidata.
7. Retornar Top-N recomendaciones y peliculas semilla.

### Recomendacion Basada en Modelo

Modelo:

```txt
rating_estimado = media_global + bias_usuario + bias_pelicula + vector_usuario · vector_pelicula
```

Entrenamiento:

- Split entrenamiento/prueba.
- Inicializacion reproducible.
- Optimizacion con SGD.
- Regularizacion L2.
- Clipping de predicciones entre 0.5 y 5.0.
- Calculo de RMSE y MAE en test.

Parametros por defecto:

```txt
n_factors = 32
n_epochs = 15
learning_rate = 0.01
regularization = 0.05
test_size = 0.2
random_state = 42
```

## Frontend Next.js

### Objetivo de Interfaz

Construir un dashboard, no un informe. La interfaz debe demostrar claramente el sistema funcionando con datos reales.

### Secciones

- Estado del backend y dataset.
- Resumen del dataset real.
- Selector de usuario.
- Peliculas calificadas por el usuario.
- Recomendaciones usuario-usuario.
- Recomendaciones item-item.
- Entrenamiento del modelo.
- Recomendaciones por factorizacion matricial.
- Buscador de peliculas similares.
- Comparacion de enfoques.

### Diseno

- Dashboard oscuro elegante.
- Tipografia clara y jerarquia visual fuerte.
- Cards metricas.
- Tablas con generos como badges.
- Estados de carga y errores visibles.
- Layout responsive.
- Componentes shadcn/ui.

## Verificacion

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
npm run build
```

### Validaciones Funcionales

- `/health` responde correctamente.
- `/dataset/summary` devuelve conteos reales del dataset.
- `/users` devuelve usuarios reales.
- `/users/1/ratings` devuelve peliculas calificadas reales.
- `/movies/search?q=toy` devuelve peliculas reales.
- `/movies/1/similar` devuelve peliculas similares.
- `/recommendations/memory/user-user/1` devuelve recomendaciones.
- `/recommendations/memory/item-item/1` devuelve recomendaciones.
- `/model/train` entrena el modelo.
- `/model/metrics` devuelve RMSE y MAE.
- `/recommendations/model/1` devuelve recomendaciones del modelo.
- `/comparison/1` compara los enfoques.
- `npm run build` del frontend finaliza correctamente.

## Resultado Esperado

La aplicacion quedara disponible en:

```txt
Backend:  http://localhost:8000
API Docs: http://localhost:8000/docs
Frontend: http://localhost:3000
```

El resultado final debe ser una herramienta lista para exposicion academica y demostracion tecnica, enfocada en funcionalidades reales de recomendacion colaborativa.
