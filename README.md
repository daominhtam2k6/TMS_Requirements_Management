# 🎓 TMS Requirements — Kho quản lý yêu cầu Hệ thống Quản lý Đào tạo

> **Cổng thông tin** của kho yêu cầu dự án **TMS (Training Management System)**.
> Mọi yêu cầu được quản lý dưới dạng **GitHub Issues**, phân tầng **NEED → FEAT → UC / SUPL**, theo dõi trên **Kanban board** và truy vết hai chiều.

| | |
|---|---|
| **Người lập** | Đào Minh Tâm — DTC245200007 — Lớp CNTT K23B |
| **Nguồn dữ liệu** | `Bai4_TMS_QuanLyYeuCau.xlsx` v2.1 (NEED → FEAT → UC/SUPL, đã xử lý GAP) |
| **Quy mô** | 14 NEED · 16 FEAT · 46 UC · 25 SUPL = **101 issues** |
| **Ưu tiên** | MoSCoW → P0 (Must) · P1 (Should) · P2 (Could) · P3 (Won't) |

## 🔗 Lối vào nhanh

| Bạn cần… | Đi tới |
|---|---|
| Xem toàn bộ yêu cầu | [Issues](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues) |
| Xem nhu cầu stakeholder (Epic NEED) | [kind:need](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues?q=is%3Aissue+label%3Akind%3Aneed) |
| Xem tính năng (Epic FEAT) | [kind:feature](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues?q=is%3Aissue+label%3Akind%3Afeature) |
| Xem Use Case (Story) | [kind:use-case](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues?q=is%3Aissue+label%3Akind%3Ause-case) |
| Xem yêu cầu bổ sung FURPS+ (Task) | [kind:supplementary](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues?q=is%3Aissue+label%3Akind%3Asupplementary) |
| Yêu cầu Must (P0) | [P0-critical](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues?q=is%3Aissue+label%3AP0-critical) |
| Tiến độ theo giai đoạn | [Milestones](https://github.com/daominhtam2k6/TMS_Requirements_Management/milestones) |
| Kanban board | [Projects](https://github.com/daominhtam2k6/TMS_Requirements_Management/projects) — xem [hướng dẫn](docs/HUONG_DAN_THIET_LAP.md#bước-6--kanban-board-6-cột) |
| **Dashboard & báo cáo tuần cho PO** | [Issue #102](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues/102) |
| Ma trận truy vết | [Traceability Matrix](docs/wiki/Traceability-Matrix.md) · [Wiki](https://github.com/daominhtam2k6/TMS_Requirements_Management/wiki) |
| Ma trận phụ thuộc tính năng | [Feature Dependency Matrix](docs/wiki/Feature-Dependency-Matrix.md) |
| Tạo yêu cầu mới | [New issue](https://github.com/daominhtam2k6/TMS_Requirements_Management/issues/new/choose) (4 mẫu) |

## 🧱 Mô hình yêu cầu

```
NEED (Epic)  ── nhu cầu stakeholder, có Origin, chỉ số đo thành công
  └─ FEAT (Epic) ── tính năng; task list chứa UC + SUPL; sub-issues = UC
       ├─ UC   (Story) ── use case: actor, mô tả, mức đặc tả, hoạt động BPMN hỗ trợ
       └─ SUPL (Task)  ── yêu cầu bổ sung FURPS+, có cách kiểm chứng
```

- **Đặt tên issue:** `[ID] Tên yêu cầu` — ví dụ `[FEAT-01] Đăng ký học phần trực tuyến`, `[UC-DK-01] Đăng ký học phần`, `[SUPL-P-01] …`.
- **Mã UC:** `UC-<nhóm>-nn` với nhóm: DK (đăng ký), MO (mở lớp), TKB, CTDT, TD (tiến độ), DIEM, TC (cổng cá nhân), CB (cảnh báo), BC (báo cáo), HP (học phí), QC (quy chế), XT (xác thực), TB (thông báo), THI, ND (người dùng).
- **Mã SUPL:** `SUPL-<loại FURPS+>-nn` — F, U, R, P, S, D (design), IM (implementation), I (interface), PH (physical), L (pháp lý).

## 🏷️ Bộ labels

| Nhóm | Labels |
|---|---|
| Loại | `type:epic` `type:story` `type:task` · `kind:need` `kind:feature` `kind:use-case` `kind:supplementary` `kind:bug` `kind:change-request` |
| NEED | `NEED-01` … `NEED-14` (gắn lên mọi FEAT/UC/SUPL truy vết về NEED đó) |
| Ưu tiên | `P0-critical` (Must) · `P1-high` (Should) · `P2-medium` (Could) · `P3-low` (Won't) |
| Trạng thái | `status:backlog` → `status:in-analysis` → `status:specified` → `status:in-dev` → `status:in-review` → `status:done` · `blocked` |
| Khác | `scope:system-wide` (SUPL áp cho toàn hệ thống, không gắn UC riêng) · `kind:report` |
| FURPS+ | `furps:functionality` `furps:usability` `furps:reliability` `furps:performance` `furps:supportability` `furps:design` `furps:implementation` `furps:interface` `furps:physical` `furps:legal` |

## 🗓️ Milestones

| Milestone | Thời gian | Nội dung (theo cột "Bản phát hành" của FEAT) |
|---|---|---|
| **Phase 1 — MVP** | tháng 1–4 | R1: FEAT-01, 02, 03, 05, 06, 10, 11, 12, 14, 15 |
| **Phase 2 — Enhanced** | tháng 5–8 | R2: FEAT-04, 07, 08, 09 |
| **Phase 3 — Advanced** | tháng 9–12 | R3: FEAT-13 |
| _(không gán)_ | — | FEAT-16 (Won't R1–R2, `status:backlog`) |

UC theo milestone của FEAT cha; SUPL theo milestone sớm nhất trong các FEAT liên quan.

## 🔄 Quy trình làm việc

1. **Ghi nhận** yêu cầu mới bằng mẫu issue → tự vào cột **Backlog**.
2. **Phân tích** (`status:in-analysis`): làm rõ, truy vết NEED, gán ưu tiên + milestone.
3. **Đặc tả & duyệt** (`status:specified`): yêu cầu được baseline; thay đổi sau đó phải qua **Change Request**.
4. **Phát triển** (`status:in-dev`) → PR ghi `Closes #số` → **In Review** → merge → **Done**.
5. Cập nhật [Traceability Matrix](docs/wiki/Traceability-Matrix.md) khi thêm/sửa liên kết.

## ⚙️ Tự động hóa trong repo

| Workflow | Việc làm |
|---|---|
| [`seed-requirements.yml`](.github/workflows/seed-requirements.yml) | Tạo labels, milestones, 101 issues từ [`requirements/tms_requirements.json`](requirements/tms_requirements.json); ghi lại thân issue với task list + cross-reference; gắn UC làm sub-issue của FEAT; sinh lại Traceability Matrix. Chạy khi bấm **Actions → Seed kho yêu cầu → Run workflow**. Chạy lại an toàn, giữ nguyên trạng thái đang có của issue. |
| [`status-labels.yml`](.github/workflows/status-labels.yml) | Issue đóng → `status:done`; mở lại → `status:in-analysis`; PR có `Closes #n` → `status:in-review`. |
| [`auto-label-new-issue.yml`](.github/workflows/auto-label-new-issue.yml) | Issue mới → gán nhãn theo mã trong tiêu đề, kế thừa NEED và milestone của FEAT, bình luận các thông tin còn thiếu. |
| [`weekly-rm-report.yml`](.github/workflows/weekly-rm-report.yml) | 08:00 thứ Hai (giờ Việt Nam) cập nhật Dashboard và đăng báo cáo tuần nhắc tên PO. Chạy tay được bằng **Run workflow**. |

Kanban board, built-in automation của Projects và Wiki cần thao tác trên giao diện: xem **[Hướng dẫn thiết lập](docs/HUONG_DAN_THIET_LAP.md)**.

## ✅ Quy tắc traceability

- Mỗi UC là sub-issue của đúng một FEAT; mỗi FEAT ghi NEED nguồn.
- Mỗi SUPL ghi FEAT **và** UC liên quan, hoặc mang nhãn `scope:system-wide`.
- UC chỉ được sang `status:specified` khi có tiêu chí chấp nhận dạng Given/When/Then.
- Kiểm tra: `python scripts/rm_report.py check` (cần [GitHub CLI](https://cli.github.com)); kết quả cũng nằm ở mục 5 của Dashboard.

## 📁 Cấu trúc

```
.github/ISSUE_TEMPLATE/   4 mẫu: Feature Request, User Story, Bug Report, Change Request
.github/workflows/        seed, status-labels, auto-label-new-issue, weekly-rm-report
requirements/             tms_requirements.json (trích từ Excel Bài 4), bai5_bo_sung.json (tiêu chí chấp nhận, SUPL → UC)
scripts/                  seed_requirements.py, rm_report.py (kiểm tra GAP, dashboard, báo cáo tuần)
docs/wiki/                Home, Traceability-Matrix, Feature-Dependency-Matrix (bản để dán vào Wiki)
docs/HUONG_DAN_THIET_LAP.md  hướng dẫn 8 bước, các bước làm tay
```
