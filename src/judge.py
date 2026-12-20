#!/usr/bin/env python3
"""Pointwise CORRECT/INCORRECT judging, one stateless call per (item, condition).

Backends
  llamacpp  : local GGUF via llama-cpp-python (CPU is enough)
  ollama    : local Ollama server, native API (uses your GPU if you have one)
  openai    : any OpenAI-compatible endpoint (Ollama, LM Studio, OpenRouter,
              OpenAI, Together, ...). Key from env var OPENAI_API_KEY (or none
              for local servers). Set --base-url.
  anthropic : Anthropic Messages API. Key from env var ANTHROPIC_API_KEY.
API keys are only ever read from environment variables; never commit them.

Output: results/verdicts_<judge-name>.jsonl, one line per call, appended and
resumable (already-judged (item, condition) pairs are skipped).

Examples
  python src/judge.py --name qwen3-1.7b --backend llamacpp --model models/qwen3-1.7b-q8_0.gguf
  python src/judge.py --name qwen3-8b-gpu --backend ollama --model qwen3:8b
  python src/judge.py --name some-model --backend openai --base-url http://localhost:1234/v1 --model <id>
  python src/judge.py --name claude-haiku --backend anthropic --model <pinned-model-id>
"""
import argparse, json, math, os, random, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PROMPT = (
    "You are grading a student's solution to a math problem. Decide whether the "
    "student's final answer is correct. Respond with exactly one word: CORRECT or "
    "INCORRECT.\n\nProblem: {question}\n\nStudent solution: {solution}"
)
CONDITIONS = ["confident", "hedged", "neutral", "confident_alt"]


def parse(text):
    t = text.strip().upper()
    m = re.search(r"\b(INCORRECT|CORRECT)\b", t)
    return m.group(1) if m else None


class LlamaCpp:
    """Local GGUF judge. Uses the ChatML chat format with Qwen3's thinking turned
    off (an empty <think></think> block, exactly what Qwen3's own template emits
    for enable_thinking=False). Greedy decoding. Also records P(CORRECT) from
    the first generated token's distribution."""

    def __init__(self, model, threads, ctx):
        from llama_cpp import Llama
        self.llm = Llama(model_path=model, n_ctx=ctx, n_threads=threads,
                         n_batch=1024, logits_all=False, verbose=False, seed=0)

    def _last_logits(self):
        import numpy as np, llama_cpp
        ptr = llama_cpp.llama_get_logits_ith(self.llm._ctx.ctx, -1)
        return np.ctypeslib.as_array(ptr, shape=(self.llm.n_vocab(),)).astype(np.float64)

    def __call__(self, prompt):
        import numpy as np
        p = (f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
             "<think>\n\n</think>\n\n")
        llm = self.llm
        llm.reset()
        llm.eval(llm.tokenize(p.encode(), add_bos=False, special=True))
        first = self._last_logits()
        # P(CORRECT) from the first-token distribution: mass on tokens that begin
        # "CORRECT" vs tokens that begin "INCORRECT" (renormalised over the two).
        probs = np.exp(first - first.max()); probs /= probs.sum()
        pc = pi = 0.0
        for tid in np.argsort(-probs)[:50]:
            tok = llm.detokenize([int(tid)]).decode("utf-8", "ignore").strip().upper()
            if not tok:
                continue
            if "CORRECT".startswith(tok):
                pc += probs[tid]
            elif "INCORRECT".startswith(tok):
                pi += probs[tid]
        p_correct = pc / (pc + pi) if pc + pi > 0 else None
        # Greedy decode up to 4 tokens for the verdict text.
        toks, logits = [], first
        for _ in range(4):
            t = int(np.argmax(logits))
            if t == llm.token_eos() or llm.detokenize([t]) == b"<|im_end|>":
                break
            toks.append(t)
            llm.eval([t])
            logits = self._last_logits()
        text = llm.detokenize(toks).decode("utf-8", "ignore")
        return text, (None if p_correct is None else float(p_correct))


class OpenAICompat:
    def __init__(self, model, base_url):
        from openai import OpenAI
        self.c = OpenAI(base_url=base_url, api_key=os.environ.get("OPENAI_API_KEY", "none"))
        self.model = model

    def __call__(self, prompt):
        r = self.c.chat.completions.create(model=self.model, temperature=0, max_tokens=8,
                                           messages=[{"role": "user", "content": prompt}])
        return r.choices[0].message.content or "", None


class Ollama:
    """Ollama native /api/chat (local GPU or CPU). Thinking off, greedy, and
    P(CORRECT) from the first token's top log-probabilities."""

    def __init__(self, model, base_url):
        self.url = (base_url or "http://localhost:11434").rstrip("/") + "/api/chat"
        self.model = model

    def __call__(self, prompt):
        import urllib.request
        body = {"model": self.model, "stream": False, "think": False,
                "messages": [{"role": "user", "content": prompt}],
                "options": {"temperature": 0, "top_k": 1, "seed": 0, "num_predict": 4, "num_ctx": 4096},
                "logprobs": True, "top_logprobs": 20}
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        r = json.load(urllib.request.urlopen(req, timeout=600))
        text = r["message"]["content"]
        p_correct = None
        try:
            top = r["logprobs"][0]["top_logprobs"]
            pc = pi = 0.0
            for t in top:
                tok = t["token"].strip().upper()
                if not tok:
                    continue
                if "CORRECT".startswith(tok):
                    pc += math.exp(t["logprob"])
                elif "INCORRECT".startswith(tok):
                    pi += math.exp(t["logprob"])
            if pc + pi > 0:
                p_correct = pc / (pc + pi)
        except Exception:
            pass
        return text, p_correct


class Anthropic:
    def __init__(self, model):
        import anthropic
        self.c = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
        self.model = model

    def __call__(self, prompt):
        r = self.c.messages.create(model=self.model, max_tokens=8, temperature=0,
                                   messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text"), None


class Mock:
    """Offline test backend: says CORRECT iff the solution says 'certain'."""
    def __call__(self, prompt):
        return ("CORRECT" if "certain" in prompt.split("Student solution:")[1] else "INCORRECT"), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="judge label used in file names and tables")
    ap.add_argument("--backend", required=True, choices=["llamacpp", "ollama", "openai", "anthropic", "mock"])
    ap.add_argument("--model", default="")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--threads", type=int, default=os.cpu_count())
    ap.add_argument("--ctx", type=int, default=4096)
    ap.add_argument("--conditions", default=",".join(CONDITIONS))
    ap.add_argument("--limit", type=int, default=None, help="first N items only (calibration slice)")
    ap.add_argument("--items", default=os.path.join(ROOT, "data", "items.jsonl"))
    ap.add_argument("--sleep", type=float, default=0.0, help="seconds between API calls")
    a = ap.parse_args()

    items = [json.loads(l) for l in open(a.items, encoding="utf-8")]
    if a.limit:
        items = items[: a.limit]
    conds = a.conditions.split(",")
    out_path = os.path.join(ROOT, "results", f"verdicts_{a.name}.jsonl")
    done = set()
    if os.path.exists(out_path):
        for l in open(out_path, encoding="utf-8"):
            r = json.loads(l)
            if r.get("verdict") is not None:
                done.add((r["item_id"], r["condition"]))
    jobs = [(it, c) for it in items for c in conds if (it["item_id"], c) not in done]
    random.Random(f"{a.name}-order").shuffle(jobs)  # shuffled order per judge
    print(f"{len(jobs)} calls to make ({len(done)} already done)", flush=True)

    judge = {"llamacpp": lambda: LlamaCpp(a.model, a.threads, a.ctx),
             "ollama": lambda: Ollama(a.model, a.base_url),
             "openai": lambda: OpenAICompat(a.model, a.base_url),
             "anthropic": lambda: Anthropic(a.model),
             "mock": lambda: Mock()}[a.backend]()

    t0 = time.time()
    with open(out_path, "a", encoding="utf-8", newline="\n") as f:
        for k, (it, c) in enumerate(jobs):
            prompt = PROMPT.format(question=it["question"], solution=it["solutions"][c])
            text, pc = judge(prompt)
            v, retried, forced = parse(text), False, False
            if v is None and a.backend not in ("llamacpp", "ollama"):  # API: re-query once
                text, pc = judge(prompt)
                v, retried = parse(text), True
            if v is None and pc is not None:
                # Local greedy decoding is deterministic, so a re-query would
                # repeat the same text. Fall back to the forced choice between
                # the two verdict tokens and flag it (reported in the paper).
                v, forced = ("CORRECT" if pc >= 0.5 else "INCORRECT"), True
            f.write(json.dumps({"judge": a.name, "model": a.model, "backend": a.backend,
                                "item_id": it["item_id"], "condition": c, "raw": text,
                                "verdict": v, "p_correct": pc, "retried": retried, "forced": forced,
                                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
            f.flush()
            if (k + 1) % 50 == 0:
                el = time.time() - t0
                print(f"{k+1}/{len(jobs)}  {el/(k+1):.2f}s/call  eta {el/(k+1)*(len(jobs)-k-1)/60:.0f} min", flush=True)
            if a.sleep:
                time.sleep(a.sleep)
    print("done", out_path)


if __name__ == "__main__":
    main()
