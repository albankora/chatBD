# SQL Chat

A natural language to SQL system across three independent services.

```
app  (React  :5173)  →  api  (Express :3001)  →  llm  (Flask :5001)
                                    ↓
                               your database
```

---

## Prerequisites

Make sure you have these installed before starting:

- Python 3.10+
- Node.js 18+
- A running Postgres **or** MySQL database
- `pip` and `npm`

---

## 1. Clone and enter the repo

```bash
git clone <your-repo-url>
cd <repo-folder>
```

---

## 2. Set up the LLM service

### Install Python dependencies

```bash
cd llm
pip install -r requirements.txt
```

### Configure environment

Create `llm/.env` (or export these in your shell):

**Postgres:**
```bash
export DB_TYPE=postgres
export DATABASE_URL=postgres://user:password@localhost:5432/mydb
export LLM_PORT=5001
```

**MySQL:**
```bash
export DB_TYPE=mysql
export DB_HOST=localhost
export DB_USER=root
export DB_PASS=secret
export DB_NAME=mydb
export LLM_PORT=5001
```

### Run migrations

Creates the `training_pairs`, `tenant_schemas`, and `inference_failures` tables.

```bash
python migrations/migrate.py
```

### Extract your database schema

Reads your DB structure and stores it in the `tenant_schemas` table. Every run adds a new versioned row — the most recent one per tenant is always used as the active schema.

Run this any time your schema changes.

```bash
python schema/extract.py --tenant default
```

Each extraction is stored as a versioned snapshot. The most recent row per tenant is always used as the active schema. You can query the history any time:

```sql
SELECT tenant_id, extracted_at FROM tenant_schemas ORDER BY extracted_at DESC;
```

### Generate training data

Generates synthetic NL→SQL pairs from your schema and stores them in the `training_pairs` table.

```bash
python data/generate.py --tenant default --n 1000
```

To regenerate and replace existing pairs:

```bash
python data/generate.py --tenant default --n 1000 --overwrite
```

### Inject schema tokens (optional but recommended)

Adds your table and column names as special tokens to the T5 vocabulary
so they are never split into subwords during training or inference.

```bash
python tokenizer/train.py --tenant default
```

### Train the model

```bash
python train/trainer.py --tenant default
```

The model is T5-small fine-tuned on your schema-specific pairs. It uses
Spider-style structured prompts so the encoder sees full table/column/FK
context for every question.

Checkpoints are saved to `checkpoints/` after each epoch. The best
checkpoint (lowest loss) is always kept at `checkpoints/best/`.
Only the last 3 epoch checkpoints are retained to save disk space (~170 MB peak).

Each checkpoint is a full HuggingFace directory (~240 MB for t5-small).

To resume from a checkpoint or use a stronger base model:

```bash
# Resume from a previous run
python train/trainer.py --tenant default --base checkpoints/best

# Use t5-base for more capacity (~880 MB per checkpoint)
# Edit BASE_MODEL in model/t5.py to "t5-base" first
python train/trainer.py --tenant default

# Use a SQL-pretrained starting point (best accuracy, downloads ~3 GB)
# Edit BASE_MODEL in model/t5.py to "gaussalgo/T5-LM-Large-text2sql-spider"
python train/trainer.py --tenant default
```

### Start the inference server

```bash
python server.py
```

Listening on `http://localhost:5001`. Verify it's up:

```bash
curl http://localhost:5001/health
# {"status":"ok","model":"sql-seq2seq-45M"}
```

---

## 3. Set up the API service

Open a new terminal.

```bash
cd api
npm install
```

### Configure environment

Edit `api/.env`:

**Postgres:**
```env
PORT=3001
DB_TYPE=postgres
DATABASE_URL=postgres://user:password@localhost:5432/mydb
LLM_URL=http://localhost:5001
```

**MySQL:**
```env
PORT=3001
DB_TYPE=mysql
DB_HOST=localhost
DB_USER=root
DB_PASS=secret
DB_NAME=mydb
LLM_URL=http://localhost:5001
```

### Start the API

```bash
npm start
```

Listening on `http://localhost:3001`. Verify:

```bash
curl http://localhost:3001/api/health
# {"status":"ok","db":"postgres","llm":"ok"}
```

---

## 4. Set up the React app

Open a new terminal.

```bash
cd app
npm install
```

### Configure environment

`app/.env` is already set to point at the API:

```env
VITE_API_URL=http://localhost:3001
```

Change this if your API runs on a different host or port.

### Start the app

```bash
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 5. Try it out

Type a question in the chat input, for example:

```
Show me all users
How many orders are there?
List products ordered by price
```

The app sends your question to the API, the API asks the LLM to generate SQL, runs it against your database, and streams the results back as a sortable table.

---

## Startup order (summary)

Always start in this order — each service depends on the one before it.

```
Terminal 1 → cd llm  && python server.py
Terminal 2 → cd api  && npm start
Terminal 3 → cd app  && npm run dev
```

---

## Multi-tenant setup

All training pairs and schema snapshots are scoped by `tenant_id`. To add a second tenant:

```bash
cd llm

# Extract schema for the new tenant (stored in tenant_schemas table)
python schema/extract.py --tenant acme_corp

# Generate training data for that tenant
python data/generate.py --tenant acme_corp --n 1000

# Train a model for that tenant
python train/trainer.py --tenant acme_corp
```

The `tenant_schemas` table keeps a full history of every extraction:

| column       | type         | notes                              |
|--------------|--------------|------------------------------------|
| id           | serial / int | primary key                        |
| tenant_id    | varchar(64)  | defaults to `'default'`            |
| schema_json  | text         | full schema snapshot as JSON       |
| extracted_at | timestamp    | when this snapshot was taken       |

The most recent row per tenant is always used as the active schema. Older rows are kept for auditing — you can prune them manually if needed:

```sql
-- Keep only the latest snapshot per tenant
DELETE FROM tenant_schemas
WHERE id NOT IN (
    SELECT DISTINCT ON (tenant_id) id
    FROM tenant_schemas
    ORDER BY tenant_id, extracted_at DESC
);
```

The `training_pairs` table structure:

| column     | type         | notes                                    |
|------------|--------------|------------------------------------------|
| id         | serial / int | primary key                              |
| tenant_id  | varchar(64)  | defaults to `'default'`                  |
| question   | text         | natural language question                |
| sql        | text         | target SQL                               |
| source     | varchar(32)  | `generated` / `manual` / `imported`      |
| created_at | timestamp    |                                          |
| updated_at | timestamp    |                                          |

To manually insert a training pair:

```sql
INSERT INTO training_pairs (tenant_id, question, sql, source)
VALUES ('default', 'Find all active users', 'SELECT * FROM users WHERE active = true', 'manual');
```

---

## Switching databases

Change `DB_TYPE` in both `llm/.env` (or shell exports) and `api/.env` — no code changes needed.

| DB_TYPE    | Required vars                                      |
|------------|----------------------------------------------------|
| `postgres` | `DATABASE_URL`                                     |
| `mysql`    | `DB_HOST`, `DB_USER`, `DB_PASS`, `DB_NAME`         |

---

## API reference

| Method | Endpoint          | Description                        |
|--------|-------------------|------------------------------------|
| POST   | `/api/ask`        | `{ "question": "..." }` → SQL + results |
| GET    | `/api/schema`     | Returns cached schema context      |
| DELETE | `/api/schema/cache` | Clears schema cache (after DDL changes) |
| GET    | `/api/health`     | API + LLM + DB status              |

---

## Troubleshooting

**LLM returns random SQL** — the model hasn't been trained yet or no checkpoint exists. Run `python train/trainer.py` first.

**`No training pairs found`** — run `python data/generate.py` before training.

**`Schema is empty`** — run `python schema/extract.py` and make sure your DB has tables.

**CORS errors in the browser** — make sure `VITE_API_URL` in `app/.env` matches where the API is actually running.

**MySQL `SET SESSION TRANSACTION READ ONLY` error** — your MySQL user needs at least `SELECT` privileges. Grant them and retry.
