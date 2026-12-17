"""Encode a batch of local strings with MiniLM using its separate CPU environment."""

import importlib
import json
import sys
from pathlib import Path


def main() -> None:
    # The optional packages live in the encoder's interpreter, outside the Tailor CLI.
    ort = importlib.import_module("onnxruntime")
    tokens = importlib.import_module("tokenizers")
    np = importlib.import_module("numpy")
    root = Path(sys.prefix)
    tokenizer = tokens.Tokenizer.from_file(str(root / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=256)
    tokenizer.enable_padding()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(root / "model.onnx"), options, providers=["CPUExecutionProvider"]
    )
    texts = json.load(sys.stdin)
    for start in range(0, len(texts), 16):
        batch = tokenizer.encode_batch(texts[start : start + 16])
        ids = np.array([row.ids for row in batch], dtype=np.int64)
        mask = np.array([row.attention_mask for row in batch], dtype=np.int64)
        states = session.run(
            None, {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        )[0]
        # With unit normalisation the token-count divisor in mean pooling cancels.
        pooled = (states * mask[:, :, None]).sum(axis=1)
        normal = pooled / np.linalg.norm(pooled, axis=1, keepdims=True)
        sys.stdout.buffer.write(normal.astype("<f4").tobytes())


if __name__ == "__main__":
    main()
