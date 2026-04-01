"""T5-based NL→SQL model wrapper.

Uses a pre-trained T5 checkpoint (default: t5-small) and fine-tunes it
on schema-specific NL→SQL pairs. Schema tokens (table/column names) are
injected into the tokenizer vocabulary so they are never split.
"""
from transformers import T5ForConditionalGeneration, T5TokenizerFast

# Starting checkpoint — swap to "t5-base" for more capacity,
# or "gaussalgo/T5-LM-Large-text2sql-spider" for a SQL-pretrained base.
BASE_MODEL = "t5-small"
MODEL_NAME = "sql-t5-small"


def load_model_and_tokenizer(checkpoint_dir: str = None, schema: dict = None):
    """
    Load T5 model + tokenizer.
    - If checkpoint_dir contains a saved fine-tune, load from there.
    - Otherwise load from BASE_MODEL (downloads on first run, ~240 MB).
    - If schema is provided, inject table/column names as special tokens.
    """
    src = checkpoint_dir if checkpoint_dir else BASE_MODEL
    tokenizer = T5TokenizerFast.from_pretrained(src)
    model     = T5ForConditionalGeneration.from_pretrained(src)

    if schema:
        _inject_schema_tokens(tokenizer, model, schema)

    return model, tokenizer


def _inject_schema_tokens(tokenizer, model, schema: dict):
    """Add table and column names as special tokens so they are never split."""
    tables    = schema.get("tables", schema)   # handle both new and legacy shape
    new_tokens = set()
    for table, cols in tables.items():
        new_tokens.add(table)
        for c in cols:
            col = c["column"] if isinstance(c, dict) else c
            new_tokens.add(col)

    added = tokenizer.add_tokens(sorted(new_tokens))
    if added:
        model.resize_token_embeddings(len(tokenizer))
