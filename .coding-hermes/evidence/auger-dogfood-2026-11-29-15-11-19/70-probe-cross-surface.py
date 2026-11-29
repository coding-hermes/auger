import json
import re

R = "/home/kara/.hermes/cache/scratch/df20"

def keys_from_cli(path):
    out = []
    for line in open(path):
        m = re.match(r"^([0-9.]+)\s+(\S+)$", line.strip())
        if m:
            out.append((m.group(2).rsplit("/", 1)[-1], float(m.group(1))))
    return out

cli = keys_from_cli(f"{R}/logs/cli-recall-cold.out")
serve = json.load(open(f"{R}/logs/serve-search.json"))
api = json.load(open(f"{R}/logs/api-recall3.json"))

def keys_from_serve(d):
    return [(h["key"].rsplit("/", 1)[-1], h.get("score")) for h in d.get("results", [])]

def keys_from_api(d):
    return [(h["key"].rsplit("/", 1)[-1], h.get("score")) for h in d.get("hits", [])]

print("CLI  :", cli)
print("serve:", keys_from_serve(serve))
print("api  :", keys_from_api(api))
print("serve envelope:", {k: serve.get(k) for k in ("namespace", "limit", "count", "tier", "embedding_healthy")})
print("api envelope  :", {k: api.get(k) for k in ("namespace", "limit", "count", "tier")})
c = [k for k, _ in cli]
s = [k for k, _ in keys_from_serve(serve)]
a = [k for k, _ in keys_from_api(api)]
print("CLI==serve:", c == s, "CLI==api:", c == a)
