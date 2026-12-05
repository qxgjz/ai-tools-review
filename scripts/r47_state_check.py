import json, io

P = "iteration_center/state.json"
with io.open(P, "r", encoding="utf-8") as f:
    s = json.load(f)

print("current_round:", s.get("current_round"))
print("last_run:", s.get("last_run"))
ct = s.get("current_todo") or []
print("current_todo count:", len(ct))
for t in ct:
    print("-", t.get("id"), "|", t.get("priority"), "|", t.get("status"), "|", t.get("assignee") or t.get("assigned_to"), "|", (t.get("title") or "")[:60])
