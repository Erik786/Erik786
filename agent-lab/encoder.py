"""Optional CPU inference over the bundled synthetic fixtures only.

Fetch a pinned MiniLM tokenizer and ONNX graph. All text encoding happens
locally. Do not send customer records to the public benchmark or CI logs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"


def download(name, target):
    url = f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}"
    with urlopen(url, timeout=100) as response, target.open("wb") as stream:
        shutil.copyfileobj(response, stream)


def embed(texts, folder):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    vocab = folder / "tokenizer.json"
    weights = folder / "model.onnx"
    download("tokenizer.json", vocab)
    download("onnx/model.onnx", weights)
    tokenizer = Tokenizer.from_file(str(vocab))
    tokenizer.enable_truncation(max_length=128)
    tokenizer.no_padding()
    config = ort.SessionOptions()
    config.intra_op_num_threads = 2
    session = ort.InferenceSession(str(weights), config, providers=["CPUExecutionProvider"])
    vectors = {}
    for text in dict.fromkeys(texts):
        tokens = tokenizer.encode(text)
        arrays = {
            "input_ids": tokens.ids, "attention_mask": tokens.attention_mask,
            "token_type_ids": tokens.type_ids,
        }
        feeds = {i.name: np.array([arrays[i.name]], dtype=np.int64) for i in session.get_inputs()}
        hidden = session.run(None, feeds)[0]
        if hidden.shape != (1, len(tokens.ids), 384):
            raise ValueError(f"Unexpected token embeddings {hidden.shape}")
        mask = np.array(tokens.attention_mask, dtype=bool)
        mean = hidden[0, mask].mean(axis=0)
        norm = np.linalg.norm(mean)
        if not (np.isfinite(norm) and norm > 0):
            raise ValueError("Invalid embedding")
        vectors[text] = mean / norm
    return vectors


def fingerprint(cases, docs):
    """Invalidate the matrix when text, scope, validity or model version changes."""
    inputs = {
        "model": MODEL, "revision": REVISION,
        "prompts": sorted((q["id"], q["tenant"], q["date"], q["question"]) for q in cases),
        "passages": sorted((d["id"], d["tenant"], d["start"], d["end"], d["title"], d["text"])
                           for d in docs),
    }
    encoded = json.dumps(inputs, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def validate(cache, cases, docs):
    if (cache["model"], cache["revision"]) != (MODEL, REVISION):
        raise ValueError("Model revision mismatch")
    if len(cases) != len({q["id"] for q in cases}) or len(docs) != len({d["id"] for d in docs}):
        raise ValueError("Duplicate fixture ID")
    if cache["inputs"] != fingerprint(cases, docs):
        raise ValueError("Stale similarity matrix. Recompute with encoder.py")
    if set(cache["scores"]) != {case["id"] for case in cases}:
        raise ValueError("Incomplete similarity matrix")


def encode(cases, docs):
    texts = [q["question"] for q in cases]
    passages = [d["title"] + ". " + d["text"] for d in docs]
    with tempfile.TemporaryDirectory() as folder:
        vectors = embed(texts + passages, Path(folder))
    result = {}
    for q in cases:
        vector = vectors[q["question"]]
        result[q["id"]] = {
            doc["id"]: round(float(vector @ vectors[title]), 6)
            for doc, title in zip(docs, passages)
            if doc["tenant"] == q["tenant"] and doc["start"] <= q["date"]
            and (not doc["end"] or q["date"] < doc["end"])
        }
    return {"model": MODEL, "revision": REVISION, "inputs": fingerprint(cases, docs), "scores": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "scores.json")
    args = parser.parse_args()
    queries, docs = [json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8"))
                     for n in ("cases", "policies")]
    output = encode(queries, docs)
    args.out.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("model", MODEL, REVISION)
    for case, values in output["scores"].items():
        print("SIMILARITY", case, json.dumps(values, separators=(",", ":"), allow_nan=False))
