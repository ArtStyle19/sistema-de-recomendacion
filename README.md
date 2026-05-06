# Sistema de Recomendacion Colaborativa

Aplicacion completa con Next.js + React + shadcn/ui y FastAPI para demostrar recomendaciones colaborativas usando el dataset real MovieLens incluido en `dataset/`.

## Funcionalidades

- Filtrado colaborativo basado en memoria usuario-usuario.
- Filtrado colaborativo basado en memoria item-item.
- Busqueda de peliculas similares por item-item.
- Factorizacion matricial basada en modelo con NumPy.
- Entrenamiento con SGD, sesgos y factores latentes.
- Evaluacion con RMSE y MAE.
- Dashboard responsive con shadcn/ui.

## Requisitos

- Python 3.11+
- Node.js 20+
- npm

## Dataset

El proyecto espera estos archivos reales:

```txt
dataset/ratings.csv
dataset/movies.csv
dataset/tags.csv
dataset/links.csv
```

`ratings.csv` y `movies.csv` son obligatorios. No existe dataset demo ni fallback artificial.

## Ejecutar Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API:

```txt
http://localhost:8000
http://localhost:8000/docs
```

## Ejecutar Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard:

```txt
http://localhost:3000
```

Si el backend corre en otra URL, usar:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

## Verificacion Rapida

```bash
curl http://localhost:8000/health
curl http://localhost:8000/dataset/summary
curl http://localhost:8000/recommendations/memory/user-user/1
curl http://localhost:8000/recommendations/memory/item-item/1
```

Para el modelo, primero entrenar:

```bash
curl -X POST http://localhost:8000/model/train \
  -H "Content-Type: application/json" \
  -d '{"n_factors":32,"n_epochs":15,"learning_rate":0.01,"regularization":0.05,"test_size":0.2,"random_state":42}'
```

Luego consultar:

```bash
curl http://localhost:8000/model/metrics
curl http://localhost:8000/recommendations/model/1
```
# sistema-de-recomendacion
