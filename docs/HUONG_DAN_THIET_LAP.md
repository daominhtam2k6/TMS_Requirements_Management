# Hướng dẫn thiết lập kho RM với GitHub (Thực hành 5.3 — 8 bước)

Trạng thái từng bước trong repo này:

| # | Bước | Cách thực hiện | Trạng thái |
|---|---|---|---|
| 1 | Repository + README "cổng thông tin" | Repo `TMS_Requirements_Management` (tương đương `tms-requirements`), [README](../README.md) | ✅ trong repo |
| 2 | 4 Issue Templates | [.github/ISSUE_TEMPLATE](../.github/ISSUE_TEMPLATE) | ✅ trong repo |
| 3 | Bộ labels | workflow `seed-requirements.yml` | ▶️ bấm Run workflow |
| 4 | Issues Epic/Story/Task + task list | workflow `seed-requirements.yml` | ▶️ bấm Run workflow |
| 5 | 3 Milestones | workflow `seed-requirements.yml` | ▶️ bấm Run workflow |
| 6 | Kanban board 6 cột | Giao diện GitHub Projects | 🖐️ làm tay (mục dưới) |
| 7 | Built-in automation | Giao diện GitHub Projects (+ workflow `status-labels.yml` bổ trợ) | 🖐️ làm tay (mục dưới) |
| 8 | Traceability | Task list + cross-reference `#số` (tự động) · Wiki (làm tay, mục dưới) | ✅ / 🖐️ |

> Bước 6–8 phần Wiki cần làm trên giao diện vì Projects (v2) chỉ điều khiển được qua GraphQL với quyền `project` của tài khoản cá nhân, còn Wiki phải tạo trang đầu tiên bằng tay trước khi đẩy được nội dung.

> **Thứ tự nên làm:** Bước 6 + 7 (tạo board, bật Auto-add) **trước**, rồi mới bấm Run workflow ở bước 3–5 — như vậy 101 issue vừa tạo sẽ tự vào cột Backlog.

---

## Bước 3–5 — chạy lại seed (khi cần)

Chạy (lần đầu và mỗi khi dữ liệu đổi): **Actions → "Seed kho yêu cầu" → Run workflow**.
Nếu Actions báo lỗi quyền: **Settings → Actions → General → Workflow permissions → Read and write permissions → Save**, rồi chạy lại.

---

## Bước 6 — Kanban board 6 cột

1. Vào [tab Projects của repo](https://github.com/daominhtam2k6/TMS_Requirements_Management/projects) → **New project** (hoặc **Link a project → New project**).
2. Chọn template **Board**, đặt tên `TMS Requirements Board` → **Create project**.
3. Trên board, bấm **⋯** ở cột bất kỳ → **Edit field "Status"** (hoặc *Settings → Fields → Status*). Sửa / thêm 6 giá trị, đúng thứ tự:
   `Backlog` → `In Analysis` → `Specified` → `In Dev` → `In Review` → `Done`
   (đổi tên `Todo` → Backlog, `In Progress` → In Dev, thêm 3 giá trị còn lại, kéo thả để sắp xếp).
4. *(Tuỳ chọn)* Thêm view **Table** "Truy vết" với các cột Labels, Milestone, và view **Roadmap** nhóm theo Milestone.
5. Trong project → **⋯ → Settings → Manage access**: đảm bảo project liên kết với repo (*Projects → Link to repository* nếu chưa thấy trong tab Projects của repo).

## Bước 7 — Built-in automation

Trong project → **⋯ → Workflows**:

| Workflow có sẵn | Cấu hình | Bật |
|---|---|---|
| **Auto-add to project** | Repository `TMS_Requirements_Management`, filter `is:issue,pr is:open` | ✅ |
| **Item added to project** | Set Status → **Backlog** | ✅ |
| **Item closed** | Set Status → **Done** | ✅ |
| **Pull request merged** | Set Status → **In Review** (đổi từ mặc định Done) | ✅ |
| Item reopened | Set Status → **In Analysis** | tuỳ chọn |

Bấm **Save and turn on workflow** cho từng mục.

**Đưa 101 issue đã có vào board:** Auto-add chỉ nhận issue *được tạo hoặc cập nhật* sau khi bật. Vì vậy sau khi bật Auto-add, vào **Actions → "Seed kho yêu cầu" → Run workflow**: workflow cập nhật lại mọi issue nên tất cả sẽ được thêm vào board.
Cách khác (máy có `gh`): `gh auth refresh -s project` rồi

```bash
PROJECT=1   # số project, xem trên URL .../projects/<số>
for i in $(seq 1 101); do
  gh project item-add $PROJECT --owner daominhtam2k6 --url https://github.com/daominhtam2k6/TMS_Requirements_Management/issues/$i
done
```

**Xếp issue vào đúng cột theo nhãn trạng thái:** mở view Table, lọc `label:status:specified` → chọn ô Status của dòng đầu, đặt *Specified* → Copy (Ctrl+C) → chọn các ô Status còn lại (Shift+click) → Paste (Ctrl+V). Làm tương tự với `label:status:in-analysis` → *In Analysis*, `label:status:backlog` → *Backlog*.

Workflow [`status-labels.yml`](../.github/workflows/status-labels.yml) bổ trợ ở mức nhãn: issue đóng → `status:done`, PR mở có `Closes #n` → `status:in-review`.

## Bước 8 — Traceability

Đã có sẵn trong issues:
- **Task list trong Epic:** mỗi NEED liệt kê FEAT; mỗi FEAT liệt kê UC (Story) và SUPL (Task) dạng `- [ ] #số` — GitHub hiện thanh tiến độ "x of y tasks".
- **Sub-issues:** UC được gắn làm sub-issue của FEAT (nếu tài khoản có tính năng này).
- **Cross-reference:** UC/SUPL ghi `#số` của FEAT và NEED → mục *"mentioned this issue"* xuất hiện ở issue cha, truy vết được hai chiều. Khi viết PR/commit, ghi `Closes #31` hoặc `Refs #15`.

**Wiki Traceability Matrix** (làm tay một lần):
1. **Settings → General → Features → Wikis** ✅ (bỏ tick *Restrict editing to collaborators* nếu muốn).
2. Vào [tab Wiki](https://github.com/daominhtam2k6/TMS_Requirements_Management/wiki) → **Create the first page** → tiêu đề `Home`, dán nội dung [docs/wiki/Home.md](wiki/Home.md) → **Save page**.
3. **New Page** → tiêu đề `Traceability-Matrix` → dán nội dung [docs/wiki/Traceability-Matrix.md](wiki/Traceability-Matrix.md) (mở file → nút **Raw** → copy). Làm tương tự với `Feature-Dependency-Matrix`.
   Hoặc bằng git sau khi đã tạo trang đầu tiên:
   ```bash
   git clone https://github.com/daominhtam2k6/TMS_Requirements_Management.wiki.git
   cp TMS_Requirements_Management/docs/wiki/*.md TMS_Requirements_Management.wiki/
   cd TMS_Requirements_Management.wiki && git add . && git commit -m "Traceability Matrix" && git push
   ```
Bản trong `docs/wiki/` được workflow seed sinh lại mỗi lần chạy (với số issue thật), nên đó là nguồn chuẩn; Wiki là bản trình bày.
