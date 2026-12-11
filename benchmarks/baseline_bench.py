"""Baseline benchmark для Basalt (Qwen4-35B-A3B).
Меряет: время до первого токена (TTFT), токенов/сек на генерацию.
Запуск: python baseline_bench.py [host]
"""
import json, sys, time, urllib.request

HOST = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
MODEL = "Qwen4-35B-A3B"

CASES = [
    ("короткий", "Ответь одним предложением: что такое рекурсия?"),
    ("средний", "Объясни в 3-4 абзацах, чем отличается REST от GraphQL."),
    ("длинный", "Напиши подробный план на 10 недель изучения Rust для человека, "
                "знающего Python. Для каждой недели: тема, практика, критерий готовности."),
]

def bench(prompt: str) -> dict:
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "max_tokens": 1024,
        "temperature": 0.7,
    }).encode()
    req = urllib.request.Request(
        HOST + "/v1/chat/completions", data=body,
        headers={"Content-Type": "application"})
    t0 = time.perf_counter()
    ttft = None
    tokens = 0
    usage = None
    text_parts = []
    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw in resp:
            line = raw.decode().strip()
            if not line.startswith("data: "):
                continue
            payload = line[6:]
            if payload == "[DONE]":
                break
            chunk = json.loads(payload)
            if chunk.get("usage"):
                usage = chunk["usage"]
            for ch in chunk.get("choices", []):
                delta = ch.get("delta", {})
                if delta.get("content"):
                    if ttft is None:
                        ttft = time.perf_counter() - t0
                    tokens += 1  # фолбэк: 1 chunk ~ 1 токен
                    text_parts.append(delta["content"])
    t_end = time.perf_counter()
    # точное число токенов берём из usage, если сервер его прислал
    comp = usage.get("completion_tokens") if usage else None
    if comp:
        tokens = comp
    gen_time = t_end - (t0 + ttft) if ttft else t_end - t0
    return {
        "ttft_sec": round(ttft or -1, 3),
        "gen_tokens": tokens,
        "gen_time_sec": round(gen_time, 2),
        "tok_per_sec": round(tokens / gen_time, 1) if gen_time > 0 else None,
        "usage": usage,
        "answer_chars": sum(len(p) for p in text_parts),
    }

results = []
for name, prompt in CASES:
    print(f"[{name}] гоняю...", flush=True)
    r = bench(prompt)
    r["case"] = name
    r["prompt"] = prompt
    results.append(r)
    print(f"[{name}] TTFT={r['ttft_sec']}s  tok/s={r['tok_per_sec']}  "
          f"tokens={r['gen_tokens']}  usage={r['usage']}", flush=True)

print(json.dumps(results, ensure_ascii=False, indent=2))