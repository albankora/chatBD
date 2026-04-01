"""T5 fine-tuning loop with checkpointing.

Usage:
    python train/trainer.py [--tenant default] [--base t5-small] [--epochs 10]
"""
import os, sys, argparse
import torch
from torch.utils.data import DataLoader
from torch.optim import AdamW

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from model.t5 import load_model_and_tokenizer
from schema.extract import load_latest
from train.dataset import NLSQLDataset
from train.schedule import cosine_with_warmup

CHECKPOINT_DIR = "checkpoints"
EPOCHS         = 10
BATCH_SIZE     = 8    # T5-small fits comfortably; reduce to 4 on CPU
LR             = 5e-4
WARMUP_STEPS   = 100
KEEP_LAST_N    = 3


def train(tenant_id: str = "default", base_model: str = None, epochs: int = EPOCHS):
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}  tenant: {tenant_id}")

    schema = load_latest(tenant_id)

    # Load pre-trained T5 + inject schema tokens into vocabulary
    model, tokenizer = load_model_and_tokenizer(
        checkpoint_dir=base_model,
        schema=schema,
    )
    model = model.to(device)

    dataset = NLSQLDataset(tokenizer, tenant_id=tenant_id)
    loader  = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=0)

    optimizer   = AdamW(model.parameters(), lr=LR, weight_decay=0.01)
    total_steps = epochs * len(loader)
    scheduler   = cosine_with_warmup(optimizer, WARMUP_STEPS, total_steps)

    best_loss = float("inf")

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0

        for batch in loader:
            input_ids      = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels         = batch["labels"].to(device)

            outputs = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels,
            )
            loss = outputs.loss
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            total_loss += loss.item()

        avg = total_loss / len(loader)
        print(f"Epoch {epoch}/{epochs}  loss={avg:.4f}  lr={scheduler.get_last_lr()[0]:.2e}")

        # Save full HuggingFace checkpoint (model + tokenizer)
        ckpt_path = os.path.join(CHECKPOINT_DIR, f"epoch_{epoch:02d}")
        model.save_pretrained(ckpt_path)
        tokenizer.save_pretrained(ckpt_path)

        if avg < best_loss:
            best_loss = avg
            best_path = os.path.join(CHECKPOINT_DIR, "best")
            model.save_pretrained(best_path)
            tokenizer.save_pretrained(best_path)
            print(f"  ↳ new best saved to {best_path}")

        # Prune old epoch checkpoints, keep best + last N
        _prune_checkpoints(CHECKPOINT_DIR, keep=KEEP_LAST_N)

    print(f"Training complete. Best loss: {best_loss:.4f}")


def _prune_checkpoints(ckpt_dir: str, keep: int):
    epoch_dirs = sorted(
        d for d in os.listdir(ckpt_dir)
        if d.startswith("epoch_") and os.path.isdir(os.path.join(ckpt_dir, d))
    )
    for old in epoch_dirs[:-keep]:
        import shutil
        shutil.rmtree(os.path.join(ckpt_dir, old))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tenant", default="default")
    parser.add_argument("--base",   default=None, help="Path to checkpoint to resume from")
    parser.add_argument("--epochs", type=int, default=EPOCHS)
    args = parser.parse_args()
    train(tenant_id=args.tenant, base_model=args.base, epochs=args.epochs)
