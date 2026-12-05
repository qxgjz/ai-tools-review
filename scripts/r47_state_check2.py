import json, io

P = "iteration_center/state.json"
with io.open(P, "r", encoding="utf-8") as f:
    s = json.load(f)

done = s.get("completed_todo") or []
print("completed count:", len(done))
for t in done[-3:]:
    print("-", t.get("id"), "|", t.get("status"), "|", t.get("assignee") or t.get("assigned_to"), "|", str(t.get("completed_at") or t.get("date") or "")[:19], "|", (t.get("title") or "")[:70])

print("--- evidence keys ---")
for k in ("ctr_optimization_20261205", "content_quality_20261205"):
    v = s.get(k)
    print(k, "=>", (list(v.keys()) if isinstance(v, dict) else v))
