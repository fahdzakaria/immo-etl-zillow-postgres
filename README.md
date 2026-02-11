# IMMO ETL (Zillow ZHVI -> Postgres)

Pipeline ETL idempotent pour charger les données mensuelles Zillow ZHVI dans Postgres, puis les explorer dans Metabase.

## Architecture

- `app_etl/extract.py`: lecture CSV + validation de schéma
- `app_etl/transform.py`: passage format wide -> long + métriques MoM/YoY
- `app_etl/load.py`: création schéma + upsert dimension/faits
- `app_etl/etl_pipeline.py`: orchestration ETL et logs
- `sql/schema.sql`: DDL des tables et vue analytique

## Prérequis

- Python 3.10+
- Docker + Docker Compose

## Démarrage rapide

```bash
cd /Users/zakariafahd/Documents/projet\ cv\ /immo
make compose-up
make install-dev
make run
```

Metabase: `http://localhost:3000`  
Postgres: `localhost:5433` (`etl_user` / `etl_password`)

## Dashboard

![IMMO Market Monitor](./Capture d’écran 2026-02-11 à 13.50.26.png)

## Qualité et tests

```bash
make lint
make test
```

Tests d'intégration Postgres (optionnels):

```bash
export IMMO_TEST_DATABASE_URL=postgresql+psycopg2://etl_user:etl_password@localhost:5433/real_estate
pytest -m integration -q
```

## Requêtes utiles

```sql
SELECT dt, AVG(zhvi) AS avg_zhvi
FROM prices_monthly
GROUP BY dt
ORDER BY dt DESC
LIMIT 12;
```

## Notes

- Le chargement `prices_monthly` est idempotent via `ON CONFLICT (region_id, dt)`.
- Les chemins du pipeline sont résolus depuis la racine projet, sans dépendre du dossier courant.
