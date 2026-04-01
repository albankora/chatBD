"""T5 inference with constrained beam search.

Two layers of constraint:
1. T5's built-in beam search (num_beams) handles fluency.
2. Post-generation sqlglot parse filters out beams that produce invalid SQL.
   The best valid beam is returned; if none are valid the best beam is returned
   with a validity flag so the caller can decide what to do.
"""
import torch
import sqlglot


def generate(model, tokenizer, prompt: str, device: str = "cpu",
             num_beams: int = 4, max_new_tokens: int = 128) -> tuple[str, float, bool]:
    """
    Returns (sql, confidence, is_valid).

    confidence: mean token probability of the chosen sequence (0–1).
    is_valid:   whether sqlglot could parse the output without errors.
    """
    model.eval()
    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        max_length=512,
        truncation=True,
    ).to(device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            num_beams=num_beams,
            num_return_sequences=num_beams,
            max_new_tokens=max_new_tokens,
            early_stopping=True,
            output_scores=True,
            return_dict_in_generate=True,
        )

    sequences = outputs.sequences          # (num_beams, seq_len)
    scores    = outputs.sequences_scores   # (num_beams,) — length-normalised log-probs

    # Decode all beams and pick the best one that parses cleanly
    candidates = []
    for seq, score in zip(sequences, scores):
        sql = tokenizer.decode(seq, skip_special_tokens=True).strip()
        valid = _is_valid_sql(sql)
        candidates.append((sql, float(score), valid))

    # Prefer valid SQL; fall back to highest-score beam
    valid_candidates = [c for c in candidates if c[2]]
    chosen = valid_candidates[0] if valid_candidates else candidates[0]

    sql, log_prob, is_valid = chosen
    confidence = round(float(torch.exp(torch.tensor(log_prob))), 4)
    return sql, confidence, is_valid


def _is_valid_sql(sql: str) -> bool:
    """Use sqlglot to check parse validity."""
    if not sql or not sql.strip():
        return False
    try:
        parsed = sqlglot.parse(sql)
        return bool(parsed) and parsed[0] is not None
    except sqlglot.errors.ParseError:
        return False
