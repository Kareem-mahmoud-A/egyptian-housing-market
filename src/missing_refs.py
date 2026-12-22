import json

rows = [json.loads(l) for l in open("/workspace/eg-housing/raw/remax/listings.jsonl")]
sale = [r["ref"] for r in rows if str(r.get("status", "")).startswith("For Sale")]
done = {json.loads(l)["ref"] for l in open("/workspace/eg-housing/raw/remax/details.jsonl")}
missing = [r for r in sale if r not in done]
open("/tmp/sale_missing.txt", "w").write("\n".join(missing) + "\n")
print("sale", len(sale), "done", len(done), "missing", len(missing))
