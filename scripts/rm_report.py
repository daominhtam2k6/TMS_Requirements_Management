#!/usr/bin/env python3
"""Kiểm tra traceability, dashboard và báo cáo tuần cho kho yêu cầu TMS.

  python scripts/rm_report.py check              # in các GAP, thoát mã 1 nếu có GAP nghiêm trọng
  python scripts/rm_report.py weekly             # cập nhật dashboard + đăng báo cáo tuần cho PO
  python scripts/rm_report.py weekly --dry-run   # chỉ in ra màn hình
  python scripts/rm_report.py label --issue 102  # gán nhãn và kiểm tra một issue mới

Dùng GitHub CLI (`gh`), cần GH_TOKEN và GITHUB_REPOSITORY.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

REPO = os.environ.get("GITHUB_REPOSITORY", "daominhtam2k6/TMS_Requirements_Management")
OWNER = REPO.split("/")[0]
WEB = f"https://github.com/{REPO}"
DASHBOARD_TITLE = "[REPORT] Dashboard quản lý yêu cầu TMS"
STATUS = [("status:backlog", "Backlog"), ("status:in-analysis", "In Analysis"), ("status:specified", "Specified"),
          ("status:in-dev", "In Dev"), ("status:in-review", "In Review"), ("status:done", "Done")]
PRIORITY = [("P0-critical", "Must"), ("P1-high", "Should"), ("P2-medium", "Could"), ("P3-low", "Won't")]
KIND = {"NEED": "kind:need", "FEAT": "kind:feature", "UC": "kind:use-case", "SUPL": "kind:supplementary",
        "BUG": "kind:bug", "CR": "kind:change-request"}
TYPE = {"NEED": "type:epic", "FEAT": "type:epic", "UC": "type:story", "SUPL": "type:task"}
FURPS = {"F": "functionality", "U": "usability", "R": "reliability", "P": "performance", "S": "supportability",
         "D": "design", "IM": "implementation", "I": "interface", "PH": "physical", "L": "legal"}
RID = re.compile(r"^\[((NEED|FEAT|UC|SUPL|BUG|CR)(?:-[A-Z0-9]+)*)\]")
AC = re.compile(r"^- \[[ xX]\] (?=.*\w)(?!.*Given … When)", re.M)
GWT = re.compile(r"^- \[[ xX]\] (?!.*Given …)Given .+When .+Then .+", re.M)   # UC phải viết theo Given/When/Then
VN = dt.timezone(dt.timedelta(hours=7))


def gh(method, path, payload=None):
    cmd = ["gh", "api", "-X", method, path] + (["--input", "-"] if payload is not None else [])
    r = subprocess.run(cmd, input=json.dumps(payload) if payload is not None else None, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{method} {path}: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def paged(path):
    out, page = [], 1
    while True:
        chunk = gh("GET", f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def parse(it):
    m = RID.match(it["title"])
    body = it.get("body") or ""
    ac_rule = GWT if m and m.group(2) == "UC" else AC
    ac_part = re.split(r"^#+ .*(?:Tiêu chí chấp nhận|tiêu chí chấp nhận).*$", body, flags=re.M)
    return {"n": it["number"], "id": m.group(1) if m else None, "kind": m.group(2) if m else None, "title": it["title"],
            "labels": {l["name"] for l in it["labels"]}, "body": body, "open": it["state"] == "open",
            "milestone": (it.get("milestone") or {}).get("title"), "updated": it["updated_at"], "created": it["created_at"],
            "closed": it.get("closed_at"), "has_ac": len(ac_part) > 1 and bool(ac_rule.search(ac_part[-1])),
            "feats": set(re.findall(r"FEAT-\d+", body)), "ucs": set(re.findall(r"UC-[A-Z]+-\d+", body)),
            "needs": set(re.findall(r"NEED-\d+", body))}


def load():
    items = [parse(i) for i in paged(f"repos/{REPO}/issues?state=all") if "pull_request" not in i]
    items = [i for i in items if i["kind"]]
    by_id = {i["id"]: i for i in items}
    for f in (i for i in items if i["kind"] == "FEAT"):   # quan hệ cha/con thật (sub-issues), không chỉ chữ trong thân
        for s in paged(f"repos/{REPO}/issues/{f['n']}/sub_issues"):
            m = RID.match(s["title"])
            if m and m.group(1) in by_id:
                by_id[m.group(1)]["parent"] = f["id"]
    return items


def label_of(i, table):
    return next((name for key, name in table if key in i["labels"]), "(chưa gán)")


def find_gaps(items):
    """Trả về [(mức, quy tắc, [issue])]; mức 'Cao' là GAP nghiêm trọng."""
    k = lambda x: [i for i in items if i["kind"] == x]
    parents = {i.get("parent") for i in k("UC")}
    rules = [
        ("Cao", "UC chưa liên kết FEAT (không có issue cha)", [i for i in k("UC") if not i.get("parent")]),
        ("Cao", "FEAT chưa truy vết về NEED", [i for i in k("FEAT") if not i["needs"]]),
        ("Cao", "SUPL chưa liên kết FEAT", [i for i in k("SUPL") if not i["feats"]]),
        ("Cao", "SUPL chưa liên kết UC (và không phải SUPL toàn hệ thống)",
         [i for i in k("SUPL") if not i["ucs"] and "scope:system-wide" not in i["labels"]]),
        ("Cao", "UC từ Specified trở đi nhưng thiếu tiêu chí chấp nhận",
         [i for i in k("UC") if not i["has_ac"] and not i["labels"] & {"status:backlog", "status:in-analysis"}]),
        ("Trung bình", "UC Must chưa có tiêu chí chấp nhận", [i for i in k("UC") if "P0-critical" in i["labels"] and not i["has_ac"]]),
        ("Thấp", "FEAT chưa có UC", [i for i in k("FEAT") if i["id"] not in parents]),
        ("Thấp", "Yêu cầu chưa gán ưu tiên P0–P3", [i for i in k("NEED") + k("FEAT") + k("UC") + k("SUPL")
                                                   if label_of(i, PRIORITY) == "(chưa gán)"]),
    ]
    return rules


def count(items, table):
    names = [n for _, n in table] + ["(chưa gán)"]
    c = {n: 0 for n in names}
    for i in items:
        c[label_of(i, table)] += 1
    return {n: v for n, v in c.items() if v or n != "(chưa gán)"}


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "—"


def pie(title, data):
    return "\n".join(["```mermaid", f"pie showData title {title}"] + [f'  "{k}" : {v}' for k, v in data.items() if v] + ["```"])


def metrics(items):
    ucs = [i for i in items if i["kind"] == "UC"]
    st, mo = count(ucs, STATUS), count(ucs, PRIORITY)
    order = [n for _, n in STATUS]
    ready = [i for i in ucs if label_of(i, STATUS) in order[2:]]
    must = [i for i in ucs if "P0-critical" in i["labels"]]
    return {"ucs": ucs, "status": st, "moscow": mo, "ready": ready, "must": must,
            "must_ready": [i for i in must if i in ready], "done": [i for i in ucs if label_of(i, STATUS) == "Done"],
            "blocked": [i for i in items if "blocked" in i["labels"] and i["open"]], "gaps": find_gaps(items)}


def signal(m):
    high = sum(len(g[2]) for g in m["gaps"] if g[0] == "Cao")
    if high or len(m["blocked"]) >= 3:
        return "🔴 Có vấn đề, cần xử lý trong tuần"
    if m["blocked"] or any(g[2] for g in m["gaps"] if g[0] == "Trung bình"):
        return "🟡 Cần theo dõi"
    return "🟢 Đúng hướng"


def links(xs, limit=8):
    return ", ".join(f"#{i['n']} {i['id']}" for i in xs[:limit]) + (f" … (+{len(xs) - limit})" if len(xs) > limit else "")


def gap_table(m):
    rows = [f"| {lv} | {name} | {len(xs)} | {links(xs) or '—'} |" for lv, name, xs in m["gaps"]]
    return "\n".join(["| Mức | Quy tắc kiểm tra | Số GAP | Issue |", "|---|---|---|---|"] + rows)


def dashboard_md(items, now):
    m, n = metrics(items), len
    feats = sorted((i for i in items if i["kind"] == "FEAT"), key=lambda i: i["id"])
    rows = []
    for f in feats:
        kids = [u for u in m["ucs"] if u.get("parent") == f["id"]]
        ok = [u for u in kids if u in m["ready"]]
        rows.append(f"| #{f['n']} {f['title'].split('] ', 1)[-1]} | {'█' * n(kids)} {n(kids)} | {n(ok)} | {pct(n(ok), n(kids))} |")
    ms = [f"| {x['title']} | {(x['due_on'] or '')[:10]} | {x['closed_issues']}/{x['open_issues'] + x['closed_issues']} |"
          for x in paged(f"repos/{REPO}/milestones?state=all")]
    return f"""> Tự cập nhật bởi `scripts/rm_report.py` · lần cuối **{now:%d/%m/%Y %H:%M}** (giờ Việt Nam). Báo cáo tuần được đăng ở phần bình luận bên dưới.

## Tình trạng chung: {signal(m)}

| Chỉ số | Giá trị |
|---|---|
| UC đã đặc tả trở lên (Specified → Done) | {n(m['ready'])}/{n(m['ucs'])} ({pct(n(m['ready']), n(m['ucs']))}) |
| UC Must đã đặc tả trở lên | {n(m['must_ready'])}/{n(m['must'])} ({pct(n(m['must_ready']), n(m['must']))}) |
| UC hoàn thành | {n(m['done'])}/{n(m['ucs'])} |
| Yêu cầu đang bị chặn | {n(m['blocked'])} |
| GAP mức Cao | {sum(n(g[2]) for g in m['gaps'] if g[0] == 'Cao')} |

## 1. Số UC theo trạng thái

{pie('UC theo trạng thái', m['status'])}

## 2. Số UC theo FEAT

| FEAT | Số UC | Đã đặc tả trở lên | Tỉ lệ |
|---|---|---|---|
""" + "\n".join(rows) + f"""

## 3. Tỉ lệ Must / Should / Could (UC)

{pie('UC theo MoSCoW', m['moscow'])}

## 4. Tiến độ theo milestone

| Milestone | Hạn | Đã đóng / Tổng |
|---|---|---|
""" + "\n".join(ms) + f"""

## 5. Kiểm tra traceability

{gap_table(m)}
"""


def weekly_md(items, now):
    m = metrics(items)
    since = (now - dt.timedelta(days=7)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new = [i for i in items if i["created"] >= since]
    closed = [i for i in items if i["closed"] and i["closed"] >= since]
    crs = [i for i in items if i["kind"] == "CR" and i["open"]]
    todo = [i for i in m["must"] if i not in m["ready"]]
    acts = [f"Xử lý GAP mức {lv}: {name} ({len(xs)})" for lv, name, xs in m["gaps"] if xs and lv != "Thấp"]
    acts += [f"Gỡ chặn: {links(m['blocked'])}"] if m["blocked"] else []
    acts += [f"PO/CCB quyết định Change Request: {links(crs)}"] if crs else []
    return f"""## Báo cáo RM tuần {now:%G-W%V} ({now:%d/%m/%Y})

@{OWNER} (PO) — **{signal(m)}**

| Chỉ số | Giá trị |
|---|---|
| UC đã đặc tả trở lên | {len(m['ready'])}/{len(m['ucs'])} ({pct(len(m['ready']), len(m['ucs']))}) |
| UC Must đã đặc tả trở lên | {len(m['must_ready'])}/{len(m['must'])} ({pct(len(m['must_ready']), len(m['must']))}) |
| UC theo trạng thái | {' · '.join(f'{k} {v}' for k, v in m['status'].items() if v)} |
| Must / Should / Could | {' / '.join(f"{m['moscow'][k]} ({pct(m['moscow'][k], len(m['ucs']))})" for k in ('Must', 'Should', 'Could'))} |
| Yêu cầu mới / đã đóng trong 7 ngày | {len(new)} / {len(closed)} |
| Đang bị chặn | {len(m['blocked'])} |

**Việc cần làm tuần này**
""" + ("\n".join(f"- {a}" for a in acts) or "- Không có việc tồn đọng.") + (f"\n- UC Must cần đặc tả tiếp: {links(todo)}" if todo else "") + f"""

{gap_table(m)}

Chi tiết và biểu đồ: xem phần mô tả của issue này. Lọc nhanh: [UC Must chưa đặc tả]({WEB}/issues?q=is%3Aissue+label%3Akind%3Ause-case+label%3AP0-critical+label%3Astatus%3Ain-analysis)
"""


def cmd_weekly(dry):
    now, items = dt.datetime.now(VN), load()
    dash, week = dashboard_md(items, now), weekly_md(items, now)
    if dry:
        print(dash, "\n\n=======\n\n", week)
        return
    issue = next((i for i in paged(f"repos/{REPO}/issues?state=open&labels=kind:report") if i["title"] == DASHBOARD_TITLE), None)
    payload = {"title": DASHBOARD_TITLE, "body": dash, "labels": ["kind:report"], "assignees": [OWNER]}
    if issue:
        gh("PATCH", f"repos/{REPO}/issues/{issue['number']}", {"body": dash})
    else:
        issue = gh("POST", f"repos/{REPO}/issues", payload)
    gh("POST", f"repos/{REPO}/issues/{issue['number']}/comments", {"body": week})
    print(f"Đã cập nhật dashboard và đăng báo cáo: {WEB}/issues/{issue['number']}")


def cmd_check():
    gaps = find_gaps(load())
    for lv, name, xs in gaps:
        print(f"[{'GAP' if xs else 'OK '}] {lv:<10} {name}: {len(xs)} {links(xs, 50)}")
    sys.exit(1 if any(xs for lv, _, xs in gaps if lv == "Cao") else 0)


def new_labels(i, feats):
    """Nhãn suy ra bằng luật từ mã trong tiêu đề và FEAT được nhắc tới. Không đoán mức ưu tiên."""
    add = {KIND[i["kind"]]} | ({TYPE[i["kind"]]} if i["kind"] in TYPE else set())
    m = re.match(r"SUPL-([A-Z]+)-", i["id"])
    if m and m.group(1) in FURPS:
        add.add("furps:" + FURPS[m.group(1)])
    if not any(l.startswith("status:") for l in i["labels"]):
        add.add("status:backlog")
    if i["kind"] in ("UC", "SUPL"):
        add |= {l for f in feats for l in (x["name"] for x in f["labels"]) if re.fullmatch(r"NEED-\d+", l)}
    return sorted(add - i["labels"])


def missing(i):
    out = []
    if i["kind"] in ("UC", "SUPL") and not i["feats"]:
        out.append("FEAT liên quan (ghi `#số FEAT-xx`)")
    if i["kind"] == "SUPL" and not i["ucs"] and "scope:system-wide" not in i["labels"]:
        out.append("UC liên quan, hoặc nhãn `scope:system-wide` nếu áp cho toàn hệ thống")
    if i["kind"] == "FEAT" and not i["needs"]:
        out.append("NEED liên quan")
    if i["kind"] in ("UC", "SUPL") and not i["has_ac"]:
        out.append("tiêu chí chấp nhận theo Given/When/Then")
    if i["kind"] in ("NEED", "FEAT", "UC", "SUPL") and label_of(i, PRIORITY) == "(chưa gán)":
        out.append("mức ưu tiên P0–P3 (do PO quyết định)")
    return out


def cmd_label(number, dry):
    i = parse(gh("GET", f"repos/{REPO}/issues/{number}"))
    if not i["kind"]:
        print("Tiêu đề không có mã [NEED|FEAT|UC|SUPL|BUG|CR]; bỏ qua.")
        return
    feats = [x for x in paged(f"repos/{REPO}/issues?state=all&labels=kind:feature")
             if (m := RID.match(x["title"])) and m.group(1) in i["feats"]] if i["feats"] else []
    add, miss = new_labels(i, feats), missing(i)
    payload = {}
    if not i["milestone"] and i["kind"] in ("UC", "SUPL"):
        nums = [f["milestone"]["number"] for f in feats if f.get("milestone")]
        payload = {"milestone": min(nums)} if nums else {}
    text = f"Đã phân loại tự động: {', '.join(f'`{l}`' for l in add) or 'không cần thêm nhãn'}." + (
        "\n\nCòn thiếu trước khi chuyển sang **In Analysis**:\n" + "\n".join(f"- [ ] {x}" for x in miss) if miss else "\n\nĐủ thông tin để phân tích.")
    print(text, payload)
    if dry:
        return
    if add:
        gh("POST", f"repos/{REPO}/issues/{number}/labels", {"labels": add})
    if payload:
        gh("PATCH", f"repos/{REPO}/issues/{number}", payload)
    gh("POST", f"repos/{REPO}/issues/{number}/comments", {"body": text})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "weekly", "label"])
    ap.add_argument("--issue", type=int)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.command == "check":
        cmd_check()
    elif a.command == "weekly":
        cmd_weekly(a.dry_run)
    else:
        if not a.issue:
            ap.error("label cần --issue")
        cmd_label(a.issue, a.dry_run)
