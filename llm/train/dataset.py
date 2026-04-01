"""Dataset loader for T5 fine-tuning.

Reads NL→SQL pairs from training_pairs table and formats each input
as a Spider-style structured prompt so T5 sees schema context during training.
"""
import os, sys
import torch
from torch.utils.data import Dataset

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from db import get_connection
from schema.extract import load_latest
from model.prompt import build_prompt


class NLSQLDataset(Dataset):
    def __init__(self, tokenizer, tenant_id: str = "default", max_src_len: int = 512, max_tgt_len: int = 128):
        self.tokenizer   = tokenizer
        self.max_src_len = max_src_len
        self.max_tgt_len = max_tgt_len
        self.schema      = load_latest(tenant_id)
        self.pairs       = self._load(tenant_id)

    def _load(self, tenant_id: str):
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            "SELECT question, sql FROM training_pairs WHERE tenant_id = %s ORDER BY id",
            (tenant_id,)
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if not rows:
            raise ValueError(
                f"No training pairs found for tenant '{tenant_id}'. "
                "Run: python data/generate.py --tenant <id>"
            )
        return [
            (r["question"] if isinstance(r, dict) else r[0],
             r["sql"]      if isinstance(r, dict) else r[1])
            for r in rows
        ]

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        question, sql = self.pairs[idx]
        prompt = build_prompt(question, self.schema)

        src = self.tokenizer(
            prompt,
            max_length=self.max_src_len,
            padding="max_length",
            truncation=True,
            return_tensors="pt",
        )
        tgt = self.tokenizer(
            sql,
            max_length=self.max_tgt_len,
            padding="max_length",
            truncation=True,
            return_tensors="pt",
        )

        labels = tgt["input_ids"].squeeze()
        # T5 convention: replace padding token id with -100 so loss ignores it
        labels[labels == self.tokenizer.pad_token_id] = -100

        return {
            "input_ids":      src["input_ids"].squeeze(),
            "attention_mask": src["attention_mask"].squeeze(),
            "labels":         labels,
        }
