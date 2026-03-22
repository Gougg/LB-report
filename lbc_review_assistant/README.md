# lbc_review_assistant

Application locale de **review assistée** pour la détection d’annonces suspectes et la préparation de dossiers de signalement.

> ⚠️ Ce projet ne pilote pas l’interface publique Leboncoin et ne clique jamais sur “Signaler l’annonce”.
> Il fonctionne en mode **review only** par défaut, avec export des dossiers et envoi optionnel vers un endpoint interne officiel.

## Fonctionnalités

- Ingestion multi-source (CSV, JSON, HTML local, saisie manuelle UI, texte brut via formulaire).  
- Normalisation robuste (texte, URL, prix, téléphone).  
- Déduplication (URL / ad_id / clés proches).  
- Scoring configurable avec mapping niveau de suspicion.  
- Génération dossier: résumé, notes, commentaire standardisé versionné.  
- Interface locale FastAPI + Jinja2 + HTMX.  
- Exports CSV/JSON (global, approuvés, audit logs, dossier individuel).  
- CLI Typer complète.  
- Client endpoint interne optionnel (`POST /reports`) avec dry-run, timeout, retries, validation forte.

## Installation locale

## Prérequis
- Python 3.12
- (Optionnel) Docker + docker-compose

## Setup Python
```bash
cd lbc_review_assistant
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Lancement
```bash
python -m cli.main runserver --host 127.0.0.1 --port 8000
```
Puis ouvrir: http://127.0.0.1:8000

## Commandes CLI

```bash
python -m cli.main seed-demo
python -m cli.main import-csv data.csv
python -m cli.main import-json data.json
python -m cli.main import-html-dir ./html_snapshots
python -m cli.main recompute-scores
python -m cli.main export-csv --path exports/cases.csv
python -m cli.main export-json --path exports/cases.json
python -m cli.main send-approved-internal --dry-run
```

## Formats d’import

### CSV/JSON champs supportés
- `listing_url`
- `ad_id`
- `title`
- `description`
- `price`
- `seller_name`
- `seller_id`
- `seller_profile_url`
- `seller_phone`
- `image_urls`
- `category`
- `location`
- `publish_date`
- `scraped_at`
- `notes`

## Revue des cas

1. Dashboard (`/`) pour les métriques et la liste filtrable.  
2. Détail (`/cases/{id}`) pour score, preuves, commentaire, validation humaine.  
3. Actions UI: approuver/rejeter, copier commentaire, mise à jour commentaire (version incrémentale).

## Exports

- CSV global / approuvé
- JSON global / approuvé
- JSON dossier individuel
- JSON audit logs

## Endpoint interne officiel (optionnel)

Le bouton d’envoi n’apparaît que si:
- `INTERNAL_REPORT_API_BASE_URL` défini
- `INTERNAL_REPORT_API_TOKEN` défini

Sinon, l’application affiche **Mode review only**.

Dry-run activable globalement et par commande/API.

## Tests

```bash
pytest
```

## Qualité

```bash
ruff check .
black --check .
```

## Docker

```bash
docker compose up --build
```

## Sécurité et limites

- Pas de scraping live obligatoire (imports offline supportés).  
- Pas de soumission formulaire public.  
- Pas de contournement/click automation sur site public.  
- Les scores sont heuristiques: validation humaine obligatoire avant envoi.  
- Les données sensibles restent en local SQLite sauf export/envoi volontaire.

## Hypothèses documentées

1. La page “réseaux/groupes” est matérialisée par la déduplication, le rapprochement vendeur/téléphone/similarité et les filtres (pas de graphe visuel JS avancé).  
2. Les pondérations sont modifiables via configuration (`SCORE_WEIGHTS_JSON`) et visibles dans `/settings`; l’éditeur UI persisté complet de réglages peut être ajouté ensuite.  
3. Import HTML local: extraction générique (title + texte principal) pour rester indépendant du markup source.

## Pourquoi le projet ne pilote pas le site public

Ce projet a une finalité de **préparation de dossier** et d’**assistance à revue humaine**. Toute action de signalement effectif est soit manuelle, soit réalisée uniquement via endpoint interne officiel du commanditaire.
