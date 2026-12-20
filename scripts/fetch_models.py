#!/usr/bin/env python3
"""Download the two judge GGUF files used in the paper into ./models/.

Default source: the Hugging Face repos (Qwen/Qwen3-8B-GGUF, unsloth/Qwen3-1.7B-GGUF).
Fallback (--source dockerhub): the identical GGUF files published under Docker Hub's
`ai/qwen3` namespace, verified by sha256. The paper's run used the Docker Hub copies:
  ai/qwen3:8B-Q4_K_M  sha256:b505f0cf69207567fdc6acec5a6d36303673a7da8cddf030f041677c85681729
  ai/qwen3:1.7b-q8_0  sha256:0becaa825564295d82e9af4d008bca5f8b7f5f73bf1c6a0b58f7c53ef26b47fd
"""
import argparse, hashlib, json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = {
    "qwen3-8b-q4_k_m.gguf": ("Qwen/Qwen3-8B-GGUF", "Qwen3-8B-Q4_K_M.gguf", "ai/qwen3", "8B-Q4_K_M",
                             "b505f0cf69207567fdc6acec5a6d36303673a7da8cddf030f041677c85681729"),
    "qwen3-1.7b-q8_0.gguf": ("unsloth/Qwen3-1.7B-GGUF", "Qwen3-1.7B-Q8_0.gguf", "ai/qwen3", "1.7b-q8_0",
                             "0becaa825564295d82e9af4d008bca5f8b7f5f73bf1c6a0b58f7c53ef26b47fd"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dockerhub(repo, tag, digest, out):
    tok = json.load(urllib.request.urlopen(
        f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo}:pull"))["token"]
    req = urllib.request.Request(f"https://registry-1.docker.io/v2/{repo}/blobs/sha256:{digest}",
                                 headers={"Authorization": "Bearer " + tok})
    with urllib.request.urlopen(req) as r, open(out, "wb") as f:
        while True:
            b = r.read(1 << 22)
            if not b:
                break
            f.write(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["hf", "dockerhub"], default="hf")
    a = ap.parse_args()
    os.makedirs(os.path.join(ROOT, "models"), exist_ok=True)
    for name, (hf_repo, hf_file, dh_repo, dh_tag, digest) in MODELS.items():
        out = os.path.join(ROOT, "models", name)
        if os.path.exists(out) and sha256(out) == digest:
            print("ok (cached)", name); continue
        print("downloading", name)
        if a.source == "hf":
            from huggingface_hub import hf_hub_download
            p = hf_hub_download(hf_repo, hf_file, local_dir=os.path.join(ROOT, "models"))
            os.replace(p, out)
        else:
            dockerhub(dh_repo, dh_tag, digest, out)
        got = sha256(out)
        print("sha256", got, "MATCH" if got == digest else "DIFFERENT from the paper's file")


if __name__ == "__main__":
    main()
