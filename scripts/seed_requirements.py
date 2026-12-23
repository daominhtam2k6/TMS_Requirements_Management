#!/usr/bin/env python3
"""Seed kho yêu cầu TMS lên GitHub Issues.

Đọc requirements/tms_requirements.json (trích từ Bai4_TMS_QuanLyYeuCau.xlsx) và:
  1. tạo / cập nhật bộ labels (loại, NEED, ưu tiên P0–P3, trạng thái, FURPS+)
  2. tạo 3 milestones (Phase 1–3)
  3. tạo issues: Epic cho NEED và FEAT, Story cho UC, Task cho SUPL
  4. ghi lại thân issue với task list + cross-reference (#số) giữa các tầng
  5. gắn UC làm sub-issue của FEAT (nếu API cho phép)
  6. sinh docs/wiki/Traceability-Matrix.md với số issue thật

Chạy lại nhiều lần an toàn: issue được nhận diện qua tiền tố tiêu đề "[ID]".

  python scripts/seed_requirements.py              # cần GITHUB_TOKEN, GITHUB_REPOSITORY
  python scripts/seed_requirements.py --dry-run    # chỉ sinh ma trận với số issue dự kiến
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "requirements" / "tms_requirements.json").read_text(encoding="utf-8"))
EXTRA = json.loads((ROOT / "requirements" / "bai5_bo_sung.json").read_text(encoding="utf-8"))  # AC, SUPL → UC (Bài 5)
MATRIX_OUT = ROOT / "docs" / "wiki" / "Traceability-Matrix.md"
DEPS_OUT = ROOT / "docs" / "wiki" / "Feature-Dependency-Matrix.md"

REPO = os.environ.get("GITHUB_REPOSITORY", "daominhtam2k6/TMS_Requirements_Management")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API = f"https://api.github.com/repos/{REPO}"
DRY = "--dry-run" in sys.argv

# ---------------------------------------------------------------- cấu hình
LABELS = [
    ("type:epic", "5319e7", "Epic — NEED hoặc FEAT, chứa task list các yêu cầu con"),
    ("type:story", "1d76db", "Story — Use Case (UC)"),
    ("type:task", "0e8a16", "Task — Yêu cầu bổ sung (SUPL, FURPS+)"),
    ("kind:need", "3e1f8a", "Nhu cầu stakeholder (NEED)"),
    ("kind:feature", "6f42c1", "Tính năng (FEAT)"),
    ("kind:use-case", "0052cc", "Use Case (UC)"),
    ("kind:supplementary", "0b6e4f", "Yêu cầu bổ sung (SUPL)"),
    ("kind:bug", "d73a4a", "Lỗi / sai lệch so với yêu cầu"),
    ("kind:change-request", "fbca04", "Yêu cầu thay đổi (CR) đối với baseline"),
    ("P0-critical", "b60205", "Must — bắt buộc"),
    ("P1-high", "d93f0b", "Should — quan trọng"),
    ("P2-medium", "fbca04", "Could — nên có"),
    ("P3-low", "c2e0c6", "Won't (lần này) — hoãn"),
    ("status:backlog", "ededed", "Mới ghi nhận, chưa phân tích"),
    ("status:in-analysis", "bfdadc", "Đang phân tích / làm rõ"),
    ("status:specified", "c5def5", "Đã đặc tả & duyệt (baselined)"),
    ("status:in-dev", "fef2c0", "Đang phát triển"),
    ("status:in-review", "f9d0c4", "Đang review / kiểm thử"),
    ("status:done", "0e8a16", "Hoàn thành"),
    ("blocked", "d73a4a", "Bị chặn bởi phụ thuộc hoặc chờ quyết định"),
    ("scope:system-wide", "5a6b7b", "SUPL áp cho toàn hệ thống, không gắn với UC riêng"),
    ("kind:report", "1b7c83", "Dashboard và báo cáo tuần cho PO"),
    ("furps:functionality", "1f883d", "F — Chức năng (độ chính xác, bảo mật, kiểm toán)"),
    ("furps:usability", "2da44e", "U — Khả dụng"),
    ("furps:reliability", "4ac26b", "R — Tin cậy"),
    ("furps:performance", "6fdd8b", "P — Hiệu năng"),
    ("furps:supportability", "aceebb", "S — Hỗ trợ / bảo trì"),
    ("furps:design", "8250df", "+ Ràng buộc thiết kế"),
    ("furps:implementation", "a475f9", "+ Ràng buộc cài đặt"),
    ("furps:interface", "c297ff", "+ Giao diện / tích hợp"),
    ("furps:physical", "d8b9ff", "+ Vật lý / hạ tầng"),
    ("furps:legal", "e99695", "+ Pháp lý / tuân thủ"),
] + [(f"NEED-{i:02d}", "0366d6", f"Truy vết về NEED-{i:02d}") for i in range(1, 15)]

MILESTONES = {
    "R1": ("Phase 1 — MVP (tháng 1–4)",
           "Release R1 — MVP: các FEAT Must (đăng ký học phần, TKB, CTĐT, điểm, cổng cá nhân, quy chế, SSO, thông báo, mở lớp, người dùng).",
           "2027-04-30T23:59:59Z"),
    "R2": ("Phase 2 — Enhanced (tháng 5–8)",
           "Release R2 — Enhanced: tiến độ học tập, cảnh báo học vụ, báo cáo thống kê, liên thông học phí.",
           "2027-08-31T23:59:59Z"),
    "R3": ("Phase 3 — Advanced (tháng 9–12)",
           "Release R3 — Advanced: quản lý lịch thi và các cải tiến nâng cao.",
           "2027-12-31T23:59:59Z"),
}
PRIORITY = {"Must": "P0-critical", "Should": "P1-high", "Could": "P2-medium"}
FURPS = [("Functionality", "furps:functionality"), ("Usability", "furps:usability"),
         ("Reliability", "furps:reliability"), ("Performance", "furps:performance"),
         ("Supportability", "furps:supportability"), ("Design", "furps:design"),
         ("Implementation", "furps:implementation"), ("Interface", "furps:interface"),
         ("Physical", "furps:physical"), ("Pháp lý", "furps:legal")]
DEP = {"H": "cứng", "S": "mềm", "D": "dữ liệu"}


def prio(v):
    return PRIORITY.get(v.split()[0] if v else "", "P3-low")


def ids(text, prefix):
    return re.findall(prefix + r"-[A-Z]*-?\d+", text or "")


# ---------------------------------------------------------------- dữ liệu
SH = {s["Mã"]: s["Stakeholder"] for s in DATA["stakeholders"]}
NEEDS, FEATS, UCS, SUPLS = DATA["needs"], DATA["feats"], DATA["ucs"], DATA["supls"]
FEAT_BY = {f["FEAT ID"]: f for f in FEATS}
NEED_FEATS = DATA["tm_need_feat"]                    # NEED -> [FEAT]
FEAT_NEEDS = {f: [n for n, fs in NEED_FEATS.items() if f in fs] for f in FEAT_BY}
FEAT_UCS = {f: [u["UC ID"] for u in UCS if u["FEAT"] == f] for f in FEAT_BY}
FEAT_SUPLS = DATA["tm_feat_supl"]                   # FEAT -> [SUPL]
SUPL_FEATS = {s["SUPL ID"]: [f for f, ss in FEAT_SUPLS.items() if s["SUPL ID"] in ss] for s in SUPLS}
UC_AC = {u: v["ac"] for u, v in EXTRA["uc"].items()}
SUPL_UCS, SYSTEM_WIDE = EXTRA["supl_uc"], set(EXTRA["supl_toan_he_thong"])
UC_SUPLS = {u["UC ID"]: [s for s, us in SUPL_UCS.items() if u["UC ID"] in us] for u in UCS}
ACTOR_SH = [("Người dùng", ["SH-03", "SH-05", "SH-06"]), ("Sinh viên", ["SH-06"]), ("Giảng viên", ["SH-05"]),
            ("Chuyên viên PĐT", ["SH-03"]), ("Trưởng khoa", ["SH-04"]), ("Trưởng bộ môn", ["SH-04"]),
            ("Chuyên viên Khảo thí", ["SH-08"]), ("Cố vấn học tập", ["SH-07"]), ("Kế toán", ["SH-09"]),
            ("Ban Giám hiệu", ["SH-01"]), ("Quản trị hệ thống", ["SH-10"])]
UC_BPMN = {}
for row in DATA["bpmn_uc"]:
    for uc in ids(row["UC hỗ trợ"], "UC"):
        UC_BPMN.setdefault(uc, []).append(f'{row["Quy trình (file .bpmn)"]} / {row["Mã hoạt động"]}: {row["Hoạt động"]} ({row["Người thực hiện"]})')

ORDER = ([n["NEED ID"] for n in NEEDS] + [f["FEAT ID"] for f in FEATS]
         + [u["UC ID"] for u in UCS] + [s["SUPL ID"] for s in SUPLS])
TITLES = {}
for n in NEEDS:
    TITLES[n["NEED ID"]] = f'[{n["NEED ID"]}] {n["Tên NEED"]}'
for f in FEATS:
    TITLES[f["FEAT ID"]] = f'[{f["FEAT ID"]}] {f["Tên FEAT"]}'
for u in UCS:
    TITLES[u["UC ID"]] = f'[{u["UC ID"]}] {u["Tên UC"]}'
for s in SUPLS:
    short = s["Mô tả"].split(";")[0].split(" (bổ sung")[0]
    TITLES[s["SUPL ID"]] = f'[{s["SUPL ID"]}] {short[:90]}'


def uc_stakeholders(u):
    actors = f'{u["Actor chính"]}; {u["Actor phụ"]}'
    codes = sorted({c for key, cs in ACTOR_SH if key in actors for c in cs})
    return ", ".join(f"{c} {SH[c]}" for c in codes)


def supl_stakeholders(s):
    codes = sorted({c for n in NEEDS if n["NEED ID"] in ids(s["NEED liên quan"], "NEED") for c in ids(n["Stakeholder"], "SH")})
    return ", ".join(f"{c} {SH[c]}" for c in codes)


def release(feat):
    r = FEAT_BY[feat]["Bản phát hành"]
    return r if r in MILESTONES else None


def earliest(feats):
    rs = sorted(r for r in (release(f) for f in feats) if r)
    return rs[0] if rs else "R1"


# ---------------------------------------------------------------- nhãn & milestone từng issue
def meta(rid):
    if rid.startswith("NEED"):
        n = next(x for x in NEEDS if x["NEED ID"] == rid)
        return ["type:epic", "kind:need", rid, prio(n["Ưu tiên (MoSCoW)"]), "status:specified"], None
    if rid.startswith("FEAT"):
        f = FEAT_BY[rid]
        st = "status:backlog" if "Hoãn" in f["Trạng thái"] else "status:specified"
        return ["type:epic", "kind:feature", prio(f["Ưu tiên (MoSCoW)"]), st] + FEAT_NEEDS[rid], release(rid)
    if rid.startswith("UC"):
        u = next(x for x in UCS if x["UC ID"] == rid)
        st = "status:specified" if rid in UC_AC else "status:in-analysis"
        return ["type:story", "kind:use-case", prio(u["Ưu tiên"]), st] + FEAT_NEEDS[u["FEAT"]], release(u["FEAT"])
    s = next(x for x in SUPLS if x["SUPL ID"] == rid)
    furps = next(lbl for key, lbl in FURPS if s["Loại FURPS+"].startswith(key))
    return (["type:task", "kind:supplementary", furps, prio(s["Ưu tiên"]), "status:specified"]
            + (["scope:system-wide"] if rid in SYSTEM_WIDE else [])
            + ids(s["NEED liên quan"], "NEED"), earliest(SUPL_FEATS[rid]))


# ---------------------------------------------------------------- thân issue
def body(rid, num):
    ref = lambda x: f"#{num[x]}" if x in num else x
    item = lambda x: f"- [ ] {ref(x)} {TITLES[x]}"
    foot = "\n\n---\n<sub>Nguồn: Bai4_TMS_QuanLyYeuCau.xlsx v2.1 · sinh tự động bởi `scripts/seed_requirements.py`</sub>"
    if rid.startswith("NEED"):
        n = next(x for x in NEEDS if x["NEED ID"] == rid)
        shs = ", ".join(f"{c} {SH.get(c, '')}".strip() for c in ids(n["Stakeholder"], "SH"))
        feats = NEED_FEATS.get(rid, [])
        return f"""## {rid} — {n['Tên NEED']}

**Phát biểu (vấn đề & mục tiêu):** {n['Phát biểu (vấn đề & mục tiêu)']}

| Thuộc tính | Giá trị |
|---|---|
| Stakeholder | {shs} |
| Origin | {n['Origin (nguồn gốc)']} |
| Loại nguồn | {n['Loại nguồn']} |
| Ưu tiên (MoSCoW) | {n['Ưu tiên (MoSCoW)']} — {n['Lý do ưu tiên']} |
| Độ ổn định | {n['Độ ổn định']} |
| Chỉ số đo thành công | {n['Chỉ số đo thành công']} |
| Trạng thái | {n['Trạng thái']} (v{n['Phiên bản']}, {n['Ngày ghi nhận']}) |
| BA phụ trách | {n['BA phụ trách']} |

### FEAT hiện thực NEED này (task list)
""" + "\n".join(item(f) for f in feats) + foot
    if rid.startswith("FEAT"):
        f = FEAT_BY[rid]
        deps = []
        for m in re.finditer(r"(FEAT-\d+)(?:\s*\(([HSD])\))?", f["Phụ thuộc (H=cứng, S=mềm, D=dữ liệu)"]):
            deps.append(f"{ref(m.group(1))} {m.group(1)} ({DEP.get(m.group(2) or 'D')})")
        ucs, supls = FEAT_UCS[rid], FEAT_SUPLS.get(rid, [])
        return f"""## {rid} — {f['Tên FEAT']}

**Mô tả:** {f['Mô tả']}

| Thuộc tính | Giá trị |
|---|---|
| Truy vết NEED | {', '.join(ref(n) + ' ' + n for n in FEAT_NEEDS[rid]) or '—'} |
| Stakeholder hưởng lợi | {f['Stakeholder hưởng lợi']} |
| Ưu tiên (MoSCoW) | {f['Ưu tiên (MoSCoW)']} |
| Kano | {f['Phân loại Kano']} |
| Bản phát hành | {f['Bản phát hành']} |
| Effort | {f['Effort (ngày công)']} ngày công |
| Rủi ro | {f['Rủi ro']} |
| Phụ thuộc | {', '.join(deps) or '—'} |
| Trạng thái | {f['Trạng thái']} · BA: {f['BA phụ trách']} |

### Use Case (Story)
""" + ("\n".join(item(u) for u in ucs) or "_Chưa có UC (xem GAP-01)._") + """

### Yêu cầu bổ sung (Task — SUPL)
""" + ("\n".join(item(s) for s in supls) or "_Chưa có SUPL._") + foot
    if rid.startswith("UC"):
        u = next(x for x in UCS if x["UC ID"] == rid)
        bp = UC_BPMN.get(rid, [])
        value = f", để {EXTRA['uc'][rid]['gia_tri']}" if rid in UC_AC else ""
        ac = UC_AC.get(rid) or ["_Chưa có tiêu chí chi tiết: BA viết theo Given/When/Then trước khi chuyển sang Specified._"]
        return f"""## {rid} — {u['Tên UC']}

**Mô tả ngắn:** {u['Mô tả ngắn']}

**User story:** Là *{u['Actor chính']}*, tôi muốn **{u['Tên UC'][0].lower() + u['Tên UC'][1:]}** trên TMS{value}.

| Thuộc tính | Giá trị |
|---|---|
| Actor chính | {u['Actor chính']} |
| Actor phụ | {u['Actor phụ']} |
| Stakeholder | {uc_stakeholders(u)} |
| Thuộc FEAT (Epic) | {ref(u['FEAT'])} {u['FEAT']} |
| Truy vết NEED | {', '.join(ref(n) + ' ' + n for n in FEAT_NEEDS[u['FEAT']])} |
| Ưu tiên | {u['Ưu tiên']} |
| Mức đặc tả | {u['Mức đặc tả']} |
| Trạng thái | {u['Trạng thái']} |

### Hoạt động BPMN (SAU) được hỗ trợ
""" + ("\n".join(f"- {b}" for b in bp) or "- —") + """

### SUPL áp dụng cho UC này
""" + ("\n".join(f"- {ref(x)} {TITLES[x]}" for x in UC_SUPLS[rid]) or "- Không có SUPL riêng; áp dụng các SUPL toàn hệ thống") + """

### Tiêu chí chấp nhận
""" + "\n".join(f"- [ ] {a}" for a in ac) + foot
    s = next(x for x in SUPLS if x["SUPL ID"] == rid)
    if rid in SYSTEM_WIDE:
        uc_txt = "Toàn hệ thống (`scope:system-wide`): áp cho mọi UC, không gắn UC riêng"
    else:
        uc_txt = "\n".join(f"- {ref(u)} {TITLES[u]}" for u in SUPL_UCS[rid])
    ac = EXTRA["supl_ac"].get(rid) or [s["Cách kiểm chứng"]]
    return f"""## {rid} — {s['Loại FURPS+']}

**Mô tả:** {s['Mô tả']}

| Thuộc tính | Giá trị |
|---|---|
| Loại FURPS+ | {s['Loại FURPS+']} |
| FEAT liên quan | {', '.join(ref(f) + ' ' + f for f in SUPL_FEATS[rid])} (gốc: {s['FEAT liên quan']}) |
| NEED liên quan | {', '.join(ref(n) + ' ' + n for n in ids(s['NEED liên quan'], 'NEED'))} |
| Stakeholder | {supl_stakeholders(s)} |
| Ưu tiên | {s['Ưu tiên']} |
| Cách kiểm chứng | {s['Cách kiểm chứng']} |

### UC liên quan
{uc_txt}

### Tiêu chí chấp nhận
""" + "\n".join(f"- [ ] {a}" for a in ac) + foot


# ---------------------------------------------------------------- ma trận dấu vết
def matrix_md(num):
    r = lambda x: f"[#{num[x]}](https://github.com/{REPO}/issues/{num[x]})" if x in num else "—"
    L = ["# Traceability Matrix — Dự án TMS", "",
         "Sinh tự động từ `requirements/tms_requirements.json` bởi `scripts/seed_requirements.py`. "
         "Mỗi ID là một issue; bấm số issue để mở. Chuỗi truy vết: **NEED (Epic) → FEAT (Epic) → UC (Story) / SUPL (Task)**.", "",
         "## 1. NEED → FEAT", "", "| NEED | Issue | Tên | FEAT | Số FEAT |", "|---|---|---|---|---|"]
    for n in NEEDS:
        fs = NEED_FEATS.get(n["NEED ID"], [])
        L.append(f'| {n["NEED ID"]} | {r(n["NEED ID"])} | {n["Tên NEED"]} | {", ".join(f"{f} {r(f)}" for f in fs)} | {len(fs) or "**0 (GAP)**"} |')
    L += ["", "## 2. FEAT → UC / SUPL", "", "| FEAT | Issue | Tên | Milestone | NEED | UC (Story) | SUPL (Task) |", "|---|---|---|---|---|---|---|"]
    for f in FEATS:
        fid = f["FEAT ID"]
        ms = MILESTONES[release(fid)][0].split(" (")[0] if release(fid) else f["Bản phát hành"]
        L.append(f'| {fid} | {r(fid)} | {f["Tên FEAT"]} | {ms} | {", ".join(FEAT_NEEDS[fid])} | '
                 f'{", ".join(f"{u} {r(u)}" for u in FEAT_UCS[fid]) or "**GAP-01 (hoãn)**"} | '
                 f'{", ".join(f"{s} {r(s)}" for s in FEAT_SUPLS.get(fid, [])) or "—"} |')
    L += ["", "## 3. UC → FEAT → NEED (backward)", "", "| UC | Issue | Tên | Actor chính | FEAT | NEED |", "|---|---|---|---|---|---|"]
    for u in UCS:
        L.append(f'| {u["UC ID"]} | {r(u["UC ID"])} | {u["Tên UC"]} | {u["Actor chính"]} | {u["FEAT"]} {r(u["FEAT"])} | {", ".join(FEAT_NEEDS[u["FEAT"]])} |')
    L += ["", "## 4. SUPL (FURPS+) → FEAT / UC / NEED", "", "| SUPL | Issue | Loại FURPS+ | FEAT | UC | NEED | Kiểm chứng |", "|---|---|---|---|---|---|---|"]
    for s in SUPLS:
        L.append(f'| {s["SUPL ID"]} | {r(s["SUPL ID"])} | {s["Loại FURPS+"]} | {", ".join(SUPL_FEATS[s["SUPL ID"]])} | {", ".join(f"{u} {r(u)}" for u in SUPL_UCS.get(s["SUPL ID"], [])) or "Toàn hệ thống"} | {s["NEED liên quan"]} | {s["Cách kiểm chứng"]} |')
    L += ["", "## 5. Ma trận NEED × FEAT", ""]
    fids = [f["FEAT ID"] for f in FEATS]
    L.append("| NEED | " + " | ".join(f.replace("FEAT-", "F") for f in fids) + " |")
    L.append("|---|" + "---|" * len(fids))
    for n in NEEDS:
        L.append(f'| {n["NEED ID"]} | ' + " | ".join("X" if f in NEED_FEATS.get(n["NEED ID"], []) else "" for f in fids) + " |")
    L += ["", "## 6. Kết quả rà soát GAP", "", "| GAP | Hướng kiểm tra | Phát hiện | Xử lý | Trạng thái |", "|---|---|---|---|---|"]
    for g in DATA["gaps"]:
        L.append(f'| {g["Mã GAP"]} | {g["Hướng kiểm tra"]} | {g["Phát hiện"]} | {g["Hướng xử lý"]} | {g["Trạng thái"]} |')
    return "\n".join(L) + "\n"


def deps_md():
    fids = [f["FEAT ID"] for f in FEATS]
    dep = {}
    for f in FEATS:
        for m in re.finditer(r"(FEAT-\d+)(?:\s*\(([HSD])\))?", f["Phụ thuộc (H=cứng, S=mềm, D=dữ liệu)"]):
            dep[(f["FEAT ID"], m.group(1))] = m.group(2) or "D"
    L = ["# Feature Dependency Matrix — Dự án TMS", "",
         "Hàng = FEAT phụ thuộc (nguồn), cột = FEAT được phụ thuộc (đích). "
         "**H** = cứng (phải xong trước), **S** = mềm (nên có trước), **D** = dữ liệu (dùng chung dữ liệu).", "",
         "| FEAT | Ưu tiên | Release | " + " | ".join(x.replace("FEAT-", "F") for x in fids) + " | H | S | D | Out | In |",
         "|---|---|---|" + "---|" * (len(fids) + 5)]
    for f in FEATS:
        a = f["FEAT ID"]
        row = [dep.get((a, b), "-" if a == b else "") for b in fids]
        cnt = {k: row.count(k) for k in "HSD"}
        indeg = sum(1 for (x, y) in dep if y == a)
        L.append(f'| {a} {f["Tên FEAT"]} | {f["Ưu tiên (MoSCoW)"]} | {f["Bản phát hành"]} | ' + " | ".join(row)
                 + f' | {cnt["H"]} | {cnt["S"]} | {cnt["D"]} | {sum(cnt.values())} | {indeg} |')
    L += ["", "## Chi tiết phụ thuộc", "", "| # | Nguồn | Đích | Loại | Kiểm tra release |", "|---|---|---|---|---|"]
    order = {"R1": 1, "R2": 2, "R3": 3}
    for i, ((a, b), k) in enumerate(dep.items(), 1):
        ra, rb = FEAT_BY[a]["Bản phát hành"], FEAT_BY[b]["Bản phát hành"]
        ok = "⚠️ đích phát hành muộn hơn nguồn" if k == "H" and order.get(rb, 9) > order.get(ra, 9) else "OK"
        L.append(f"| {i} | {a} ({ra}) | {b} ({rb}) | {DEP[k]} ({k}) | {ok} |")
    L += ["", "## Thứ tự phát triển gợi ý (theo phụ thuộc cứng)", ""]
    done, level = set(), 1
    hard = {a: {b for (x, b), k in dep.items() if x == a and k == "H"} for a in fids}
    while len(done) < len(fids):
        ready = [a for a in fids if a not in done and hard[a] <= done]
        if not ready:
            L.append("- (còn phụ thuộc vòng: " + ", ".join(a for a in fids if a not in done) + ")"); break
        L.append(f"{level}. " + ", ".join(f'{a} {FEAT_BY[a]["Tên FEAT"]}' for a in ready))
        done |= set(ready); level += 1
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- GitHub API
def call(method, path, payload=None, ok404=False):
    url = path if path.startswith("http") else API + path
    data = json.dumps(payload).encode() if payload is not None else None
    for attempt in range(6):
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "tms-rm-seed",
            "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            if e.code == 404 and ok404:
                return None
            if e.code in (403, 429) and ("rate limit" in msg.lower() or "secondary" in msg.lower()):
                wait = int(e.headers.get("Retry-After") or 60)
                print(f"  rate limited, chờ {wait}s"); time.sleep(wait); continue
            if e.code >= 500 and attempt < 5:
                time.sleep(5); continue
            raise RuntimeError(f"{method} {path} -> {e.code}: {msg[:300]}")
    raise RuntimeError(f"{method} {path}: hết lượt thử")


def paged(path):
    out, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        chunk = call("GET", f"{path}{sep}per_page=100&page={page}")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def main():
    DEPS_OUT.write_text(deps_md(), encoding="utf-8")
    if DRY:
        num = {rid: i + 1 for i, rid in enumerate(ORDER)}
        MATRIX_OUT.write_text(matrix_md(num), encoding="utf-8")
        print(f"dry-run: {len(ORDER)} issue dự kiến, đã ghi {MATRIX_OUT.relative_to(ROOT)}")
        return

    print("== Labels")
    have = {l["name"] for l in paged("/labels")}
    for name, color, desc in LABELS:
        if name in have:
            call("PATCH", "/labels/" + urllib.request.quote(name), {"color": color, "description": desc})
        else:
            call("POST", "/labels", {"name": name, "color": color, "description": desc})
    print(f"  {len(LABELS)} labels")

    print("== Milestones")
    ms_have = {m["title"]: m["number"] for m in paged("/milestones?state=all")}
    ms = {}
    for key, (title, desc, due) in MILESTONES.items():
        if title not in ms_have:
            ms_have[title] = call("POST", "/milestones", {"title": title, "description": desc, "due_on": due})["number"]
        ms[key] = ms_have[title]
    print(f"  {ms}")

    print("== Issues (lượt 1: tạo)")
    existing = {}
    for it in paged("/issues?state=all"):
        if "pull_request" in it:
            continue
        m = re.match(r"\[([A-Z]+-[A-Z]*-?\d+)\]", it["title"])
        if m:
            existing[m.group(1)] = it
    num, node = {}, {}
    for rid in ORDER:
        labels, rel = meta(rid)
        if rid in existing:
            it = existing[rid]
        else:
            it = call("POST", "/issues", {"title": TITLES[rid], "body": "_Đang khởi tạo…_",
                                          "labels": labels, **({"milestone": ms[rel]} if rel else {})})
            time.sleep(1.2)
            print(f"  #{it['number']} {TITLES[rid]}")
        num[rid], node[rid] = it["number"], it["id"]

    print("== Issues (lượt 2: thân + task list + cross-reference)")
    for rid in ORDER:
        labels, rel = meta(rid)
        if rid in existing:  # chạy lại: giữ trạng thái và nhãn blocked đang có trên issue
            now = {l["name"] for l in existing[rid]["labels"]}
            if any(l.startswith("status:") for l in now):
                labels = [l for l in labels if not l.startswith("status:")] + sorted(l for l in now if l.startswith("status:"))
            labels += ["blocked"] if "blocked" in now else []
        payload = {"title": TITLES[rid], "body": body(rid, num), "labels": labels}
        if rel:
            payload["milestone"] = ms[rel]
        call("PATCH", f"/issues/{num[rid]}", payload)
        time.sleep(0.8)

    print("== Sub-issues FEAT → UC")
    for fid, ucs in FEAT_UCS.items():
        try:
            current = {s["number"] for s in call("GET", f"/issues/{num[fid]}/sub_issues?per_page=100") or []}
            for u in ucs:
                if num[u] not in current:
                    call("POST", f"/issues/{num[fid]}/sub_issues", {"sub_issue_id": node[u]})
                    time.sleep(0.5)
        except RuntimeError as e:
            print(f"  bỏ qua sub-issues ({e})")
            break

    MATRIX_OUT.write_text(matrix_md(num), encoding="utf-8")
    print(f"Xong: {len(ORDER)} issues; ma trận ở {MATRIX_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
