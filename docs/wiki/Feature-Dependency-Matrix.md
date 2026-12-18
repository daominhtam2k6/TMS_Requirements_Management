# Feature Dependency Matrix — Dự án TMS

Hàng = FEAT phụ thuộc (nguồn), cột = FEAT được phụ thuộc (đích). **H** = cứng (phải xong trước), **S** = mềm (nên có trước), **D** = dữ liệu (dùng chung dữ liệu).

| FEAT | Ưu tiên | Release | F01 | F02 | F03 | F04 | F05 | F06 | F07 | F08 | F09 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | H | S | D | Out | In |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FEAT-01 Đăng ký học phần trực tuyến | Must | R1 | - |  | H |  |  |  |  |  |  |  | H | S |  | H |  |  | 3 | 1 | 0 | 4 | 4 |
| FEAT-02 Xếp thời khóa biểu tự động | Must | R1 |  | - | H |  |  |  |  |  |  |  |  |  |  | H |  |  | 2 | 0 | 0 | 2 | 2 |
| FEAT-03 Quản lý chương trình đào tạo và danh mục học phần | Must | R1 |  |  | - |  |  |  |  |  |  | S |  |  |  |  |  |  | 0 | 1 | 0 | 1 | 4 |
| FEAT-04 Theo dõi tiến độ học tập | Should | R2 |  |  | H | - | H |  |  |  |  |  |  |  |  |  |  |  | 2 | 0 | 0 | 2 | 1 |
| FEAT-05 Quản lý điểm | Must | R1 | D |  |  |  | - |  |  |  |  |  | H |  |  |  |  |  | 1 | 0 | 1 | 2 | 3 |
| FEAT-06 Cổng thông tin cá nhân | Must | R1 |  | D |  |  |  | - |  |  |  |  | H |  |  |  |  |  | 1 | 0 | 1 | 2 | 0 |
| FEAT-07 Cảnh báo học vụ sớm | Should | R2 |  |  |  |  | H |  | - |  |  | H |  | S |  |  |  |  | 2 | 1 | 0 | 3 | 0 |
| FEAT-08 Báo cáo và thống kê đào tạo | Should | R2 | D |  |  |  | D |  |  | - |  |  |  |  |  |  |  |  | 0 | 0 | 2 | 2 | 0 |
| FEAT-09 Liên thông học phí | Should | R2 | H |  |  |  |  |  |  |  | - |  |  |  |  |  |  |  | 1 | 0 | 0 | 1 | 0 |
| FEAT-10 Cấu hình quy chế đào tạo | Must | R1 |  |  |  |  |  |  |  |  |  | - |  |  |  |  |  |  | 0 | 0 | 0 | 0 | 2 |
| FEAT-11 Xác thực và phân quyền | Must | R1 |  |  |  |  |  |  |  |  |  |  | - |  |  |  |  |  | 0 | 0 | 0 | 0 | 5 |
| FEAT-12 Thông báo đa kênh | Should | R1 |  |  |  |  |  |  |  |  |  |  | H | - |  |  |  |  | 1 | 0 | 0 | 1 | 2 |
| FEAT-13 Quản lý lịch thi | Could | R3 | D | S |  |  |  |  |  |  |  |  |  |  | - |  |  |  | 0 | 1 | 1 | 2 | 0 |
| FEAT-14 Mở lớp học phần và quản lý đợt đăng ký | Must | R1 |  |  | H |  |  |  |  |  |  |  |  |  |  | - |  |  | 1 | 0 | 0 | 1 | 2 |
| FEAT-15 Quản lý người dùng và hồ sơ | Must | R1 |  |  |  |  |  |  |  |  |  |  | H |  |  |  | - |  | 1 | 0 | 0 | 1 | 0 |
| FEAT-16 Gợi ý lộ trình môn học bằng AI | Won't (R1–R2) | Sau R3 |  |  |  | H |  |  |  |  |  |  |  |  |  |  |  | - | 1 | 0 | 0 | 1 | 0 |

## Chi tiết phụ thuộc

| # | Nguồn | Đích | Loại | Kiểm tra release |
|---|---|---|---|---|
| 1 | FEAT-01 (R1) | FEAT-03 (R1) | cứng (H) | OK |
| 2 | FEAT-01 (R1) | FEAT-11 (R1) | cứng (H) | OK |
| 3 | FEAT-01 (R1) | FEAT-14 (R1) | cứng (H) | OK |
| 4 | FEAT-01 (R1) | FEAT-12 (R1) | mềm (S) | OK |
| 5 | FEAT-02 (R1) | FEAT-14 (R1) | cứng (H) | OK |
| 6 | FEAT-02 (R1) | FEAT-03 (R1) | cứng (H) | OK |
| 7 | FEAT-03 (R1) | FEAT-10 (R1) | mềm (S) | OK |
| 8 | FEAT-04 (R2) | FEAT-03 (R1) | cứng (H) | OK |
| 9 | FEAT-04 (R2) | FEAT-05 (R1) | cứng (H) | OK |
| 10 | FEAT-05 (R1) | FEAT-11 (R1) | cứng (H) | OK |
| 11 | FEAT-05 (R1) | FEAT-01 (R1) | dữ liệu (D) | OK |
| 12 | FEAT-06 (R1) | FEAT-02 (R1) | dữ liệu (D) | OK |
| 13 | FEAT-06 (R1) | FEAT-11 (R1) | cứng (H) | OK |
| 14 | FEAT-07 (R2) | FEAT-05 (R1) | cứng (H) | OK |
| 15 | FEAT-07 (R2) | FEAT-10 (R1) | cứng (H) | OK |
| 16 | FEAT-07 (R2) | FEAT-12 (R1) | mềm (S) | OK |
| 17 | FEAT-08 (R2) | FEAT-01 (R1) | dữ liệu (D) | OK |
| 18 | FEAT-08 (R2) | FEAT-05 (R1) | dữ liệu (D) | OK |
| 19 | FEAT-09 (R2) | FEAT-01 (R1) | cứng (H) | OK |
| 20 | FEAT-12 (R1) | FEAT-11 (R1) | cứng (H) | OK |
| 21 | FEAT-13 (R3) | FEAT-01 (R1) | dữ liệu (D) | OK |
| 22 | FEAT-13 (R3) | FEAT-02 (R1) | mềm (S) | OK |
| 23 | FEAT-14 (R1) | FEAT-03 (R1) | cứng (H) | OK |
| 24 | FEAT-15 (R1) | FEAT-11 (R1) | cứng (H) | OK |
| 25 | FEAT-16 (Sau R3) | FEAT-04 (R2) | cứng (H) | OK |

## Thứ tự phát triển gợi ý (theo phụ thuộc cứng)

1. FEAT-03 Quản lý chương trình đào tạo và danh mục học phần, FEAT-08 Báo cáo và thống kê đào tạo, FEAT-10 Cấu hình quy chế đào tạo, FEAT-11 Xác thực và phân quyền, FEAT-13 Quản lý lịch thi
2. FEAT-05 Quản lý điểm, FEAT-06 Cổng thông tin cá nhân, FEAT-12 Thông báo đa kênh, FEAT-14 Mở lớp học phần và quản lý đợt đăng ký, FEAT-15 Quản lý người dùng và hồ sơ
3. FEAT-01 Đăng ký học phần trực tuyến, FEAT-02 Xếp thời khóa biểu tự động, FEAT-04 Theo dõi tiến độ học tập, FEAT-07 Cảnh báo học vụ sớm
4. FEAT-09 Liên thông học phí, FEAT-16 Gợi ý lộ trình môn học bằng AI
