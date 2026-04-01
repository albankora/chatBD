# llm

Python seq2seq model for NL→SQL.

## Setup

```bash
pip install -r requirements.txt
```

## First-time DB setup

```bash
# Run migrations (creates training_pairs table)
python migrations/migrate.py

# Extract schema from your DB
python schema/extract.py

# Generate synthetic training data (stored in DB, not a file)
python data/generate.py --tenant default --n 1000

# To regenerate and overwrite existing pairs:
python data/generate.py --tenant default --n 1000 --overwrite

# Optional: export to dataset.jsonl for inspection
python data/generate.py --tenant default --export
```

## Training

```bash
# Train for the default tenant
python train/trainer.py --tenant default

# Train for a specific tenant (multi-tenant)
python train/trainer.py --tenant acme_corp
```

## Inference server

```bash
python server.py   # listens on :5001
```

## Multi-tenant notes

All training pairs are scoped by `tenant_id`. To add pairs for a new tenant:

```bash
python data/generate.py --tenant new_tenant --n 500
```

The `training_pairs` table schema:

| column     | type        | notes                              |
|------------|-------------|------------------------------------|
| id         | serial      |                                    |
| tenant_id  | varchar(64) | default `'default'`                |
| question   | text        |                                    |
| sql        | text        |                                    |
| source     | varchar(32) | `generated` / `manual` / `imported`|
| created_at | timestamp   |                                    |
| updated_at | timestamp   |                                    |
