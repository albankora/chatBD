"""Spider-style structured prompt builder.

Input format fed to the T5 encoder:
    translate English to SQL:
    Table users: id (integer), name (text), email (text)
    Table orders: id (integer), user_id (integer) [FK -> users.id], total (numeric)
    Question: How many orders does each user have?

This format closely matches what SQL-pretrained T5 models expect and gives
the model explicit join topology rather than a flat string.
"""


def build_prompt(question: str, schema: dict) -> str:
    """
    Build a structured prompt from a question and schema dict.
    schema shape: { "tables": {...}, "relations": [...] }
    Also accepts legacy flat shape { table: [cols] } for backwards compat.
    """
    tables    = schema.get("tables", schema)
    relations = schema.get("relations", [])

    # Index FK info: (from_table, from_col) -> (to_table, to_col)
    fk_index = {}
    for rel in relations:
        key = (rel["from_table"], rel["from_column"])
        fk_index[key] = (rel["to_table"], rel["to_column"])

    lines = ["translate English to SQL:"]
    for table, cols in tables.items():
        col_parts = []
        for c in cols:
            col_name = c["column"] if isinstance(c, dict) else c
            col_type = c.get("type", "text") if isinstance(c, dict) else "text"
            fk = fk_index.get((table, col_name))
            if fk:
                col_parts.append(f"{col_name} ({col_type}) [FK -> {fk[0]}.{fk[1]}]")
            else:
                col_parts.append(f"{col_name} ({col_type})")
        lines.append(f"Table {table}: {', '.join(col_parts)}")

    lines.append(f"Question: {question}")
    return "\n".join(lines)


def build_prompt_from_context_string(question: str, schema_context: str) -> str:
    """
    Lightweight version used at inference time when the API passes a
    pre-built context string instead of the full schema dict.
    """
    return f"translate English to SQL:\n{schema_context}\nQuestion: {question}"
