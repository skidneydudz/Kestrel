"""DudZ Kestrel 2.2 local benchmark. Python 3.10+ standard library only."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import statistics as stats
import time

HERE = Path(__file__).resolve().parent


def request(port, route, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=300)
    try:
        payload = json.dumps(body) if body is not None else None
        conn.request("POST" if payload else "GET", route, payload,
                     {"Content-Type": "application/json"} if payload else {})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"{route} returned HTTP {response.status}")
        return json.loads(response.read())
    finally:
        conn.close()


def sample(port, prompt, length):
    start = time.perf_counter()
    result = request(port, "/completion", dict(
        prompt=prompt, n_predict=length, ignore_eos=True, temperature=0,
        repeat_penalty=1, seed=42, cache_prompt=False, stream=False))
    elapsed = time.perf_counter() - start
    timing = result["timings"]
    if result.get("truncated") or timing["predicted_n"] != length:
        raise RuntimeError("Incomplete generation. Check context length and server settings.")
    return dict(tokens=length, seconds=elapsed, whole_tps=length/elapsed,
                decode_tps=(length-1)*1000/timing["predicted_ms"],
                sha256=hashlib.sha256(result["content"].encode("utf8")).hexdigest())


def run(port, layout):
    fixture = json.loads((HERE/"prompts.json").read_text(encoding="utf8"))
    models = request(port, "/v1/models")["data"]
    if not any(m["id"] == "DudZ-Kestrel" for m in models):
        raise RuntimeError("Start the supplied Kestrel server on this port first.")
    prompts = fixture["prompts"]
    sample(port, next(iter(prompts.values())), 2)
    sample(port, fixture["warmup"], 129)
    rows = []
    for length in [129, 129, 129, 513]:
        for name, prompt in prompts.items():
            r = sample(port, prompt, length)
            r["prompt"] = name
            r["matches_reference"] = r["sha256"] == fixture["reference"][str(length)][name]
            rows.append(r)
            print(f"{len(rows):2}/24  {name:16} {length} tokens   {r['decode_tps']:.2f} tokens/s", flush=True)
    def aggregate(length, field):
        return stats.mean(stats.median(r[field] for r in rows
                                       if r["tokens"] == length and r["prompt"] == name)
                          for name in prompts)
    summary = dict(short_tps=aggregate(129, "decode_tps"), long_tps=aggregate(513, "decode_tps"),
                   short_whole_tps=aggregate(129, "whole_tps"),
                   matched=sum(r["matches_reference"] for r in rows), total=len(rows))
    return dict(version="2.2", layout_as_selected_by_user=layout, summary=summary, samples=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--model", required=True, choices=["Fast", "Compact"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output filename.")
    report = run(args.port, args.model)
    with args.output.open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report["summary"], indent=2))
