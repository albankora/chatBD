"""Schema token injection utility.

T5 ships with its own tokenizer — we don't train a custom BPE anymore.
This script adds all table/column names from the tenant's schema as
special tokens to a saved T5 checkpoint so they are never split.

Run this after extract.py and before trainer.py if you want to pre-bake
the tokens into a base checkpoint before fine-tuning.

Usage:
    python tokenizer/train.py [--tenant default] [--checkpoint checkpoints/best]
"""
import os, sys, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from model.t5 import load_model_and_tokenizer
from schema.extract import load_latest


def inject(tenant_id: str = "default", checkpoint: str = None):
    schema = load_latest(tenant_id)
    model, tokenizer = load_model_and_tokenizer(checkpoint_dir=checkpoint, schema=schema)

    out = checkpoint or os.path.join("checkpoints", "tokenized_base")
    os.makedirs(out, exist_ok=True)
    model.save_pretrained(out)
    tokenizer.save_pretrained(out)

    tables = schema.get("tables", schema)
    token_count = sum(1 for t, cols in tables.items() for _ in ([t] + cols))
    print(f"Injected schema tokens for tenant '{tenant_id}' → {out}")
    print(f"Vocabulary size: {len(tokenizer)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tenant",     default="default")
    parser.add_argument("--checkpoint", default=None)
    args = parser.parse_args()
    inject(tenant_id=args.tenant, checkpoint=args.checkpoint)
