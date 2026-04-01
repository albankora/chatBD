"""Flask inference API — POST /infer, GET /health"""
import os
import torch
from flask import Flask, request, jsonify

from model.t5 import load_model_and_tokenizer, MODEL_NAME
from model.prompt import build_prompt
from inference.generate import generate
from inference.validator import validate_sql
from schema.extract import load_latest

app = Flask(__name__)

CHECKPOINT_DIR = "checkpoints"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

best_ckpt = os.path.join(CHECKPOINT_DIR, "best")
ckpt = best_ckpt if os.path.isdir(best_ckpt) else None

print(f"Loading model from: {ckpt or 'pre-trained base (no fine-tune found)'}")
model, tokenizer = load_model_and_tokenizer(checkpoint_dir=ckpt)
model = model.to(device)
model.eval()
print(f"Model ready on {device}")

# Per-tenant schema cache — populated on first request per tenant
_schema_cache: dict = {}

def _get_schema(tenant_id: str) -> dict:
    if tenant_id not in _schema_cache:
        _schema_cache[tenant_id] = load_latest(tenant_id)
    return _schema_cache[tenant_id]


@app.post("/infer")
def infer():
    body      = request.get_json(force=True)
    question  = body.get("question", "").strip()
    tenant_id = body.get("tenant_id", "default")

    if not question:
        return jsonify({"error": "question is required"}), 400

    try:
        schema = _get_schema(tenant_id)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    prompt = build_prompt(question, schema)
    sql, confidence, is_valid = generate(model, tokenizer, prompt, device=str(device))

    valid, err = validate_sql(sql)
    if not valid:
        return jsonify({"error": f"Invalid SQL generated: {err}", "raw_sql": sql}), 422

    return jsonify({
        "sql":        sql,
        "confidence": confidence,
        "valid":      is_valid,
        "tenant_id":  tenant_id,
    })


@app.post("/schema/refresh")
def refresh_schema():
    """Clear in-memory schema cache so the next request reloads from DB."""
    tenant_id = request.get_json(force=True).get("tenant_id", "default")
    _schema_cache.pop(tenant_id, None)
    return jsonify({"message": f"Schema cache cleared for tenant '{tenant_id}'"})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model": MODEL_NAME, "device": str(device)})


if __name__ == "__main__":
    port = int(os.environ.get("LLM_PORT", 5001))
    app.run(host="0.0.0.0", port=port)
