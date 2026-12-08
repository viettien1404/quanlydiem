# TINHOC SCORE — QUẢN LÝ ĐIỂM TIN HỌC THEO TT22/2021

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white" alt="Python Version" />
  <img src="https://img.shields.io/badge/UI-Tkinter-FF6F00?style=flat" alt="UI Kit" />
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white" alt="Database" />
  <img src="https://img.shields.io/badge/Excel-openpyxl-217346?logo=microsoft-excel&logoColor=white" alt="Excel" />
  <img src="https://img.shields.io/badge/Charts-Matplotlib-11557c?style=flat" alt="Charts" />
  <img src="https://img.shields.io/badge/Data-Pandas-150458?logo=pandas&logoColor=white" alt="Pandas" />
  <img src="https://img.shields.io/badge/Standard-TT22%2F2021-red?style=flat" alt="TT22" />
</p>

---

## 📖 MỤC LỤC

1. [Giới Thiệu Chung](#-giới-thiệu-chung)
2. [Tính Năng Nổi Bật](#-tính-năng-nổi-bật)
3. [Kiến Trúc Hệ Thống](#-kiến-trúc-hệ-thống)
4. [Cấu Trúc Thư Mục Dự Án](#-cấu-trúc-thư-mục-dự-án)
5. [Hướng Dẫn Cài Đặt & Khởi Chạy](#-hướng-dẫn-cài-đặt--khởi-chạy)
6. [Công Thức Tính Điểm (TT22/2021)](#-công-thức-tính-điểm-tt222021)
7. [Định Dạng File Excel](#-định-dạng-file-excel)
8. [Quy Trình Sử Dụng & Mẹo](#-quy-trình-sử-dụng--mẹo)
9. [Kiểm Thử Nhanh](#-kiểm-thử-nhanh)
10. [Thông Tin Phát Triển](#-thông-tin-phát-triển)

---

## 🌟 GIỚI THIỆU CHUNG

**TINHOC SCORE** là ứng dụng desktop được phát triển bằng **Python**, hỗ trợ giáo viên quản lý điểm và xếp loại học tập **môn Tin học** cho học sinh THCS/THPT theo **Thông tư 22/2021/TT-BGDĐT** của Bộ Giáo dục và Đào tạo.

Ứng dụng sử dụng **Tkinter** để xây dựng giao diện, kết hợp **SQLite** để lưu trữ dữ liệu, **openpyxl** để nhập/xuất Excel và **Matplotlib + Pandas** để trực quan hóa thống kê.

Phần mềm giúp tự động hóa việc tính **Điểm trung bình môn học kỳ (ĐTBmhk)**, **Điểm trung bình môn cả năm (ĐTBmcn)** và **xếp loại học tập** (Tốt / Khá / Đạt / Chưa đạt), giảm thiểu sai sót so với tính tay và tiết kiệm thời gian cho giáo viên.

---

## ✨ TÍNH NĂNG NỔI BẬT

- 🏫 **Quản lý lớp học:** Thêm, sửa, xóa lớp theo khối (6–12) và năm học; hỗ trợ thêm năm học mới với kiểm tra định dạng `YYYY-YYYY`.
- 👨‍🎓 **Quản lý học sinh:** CRUD học sinh, tìm kiếm không phân biệt dấu tiếng Việt, nhập hàng loạt từ Excel, tải file mẫu chuẩn.
- 📝 **Quản lý điểm linh hoạt:** Nhập điểm trực tiếp trên bảng (bấm đúp ô, `Enter` lưu và xuống dòng, `Esc` hủy), nhập cả dòng qua hộp thoại hoặc nhập hàng loạt từ Excel.
- 🧮 **Tính điểm tự động theo TT22:** ĐTBmhk và ĐTBmcn được tính realtime; chỉ tính khi có đủ Giữa kỳ + Cuối kỳ; điểm TX để trống không bị tính là 0.
- ⚙️ **Tùy chỉnh hệ số:** Cho phép đổi hệ số Giữa kỳ / Cuối kỳ (mặc định 2 và 3) ngay trong ứng dụng.
- 📊 **Thống kê trực quan:** 4 tab phân tích — Phổ điểm, Tỷ lệ xếp loại, So sánh ĐTB giữa các lớp, Danh sách học sinh giảm điểm HK1 → HK2.
- 📤 **Xuất Excel:** Xuất bảng điểm học kỳ và bảng tổng hợp cả năm (ĐTBmcn + xếp loại CN) ra file `.xlsx`.
- 🎨 **Giao diện thân thiện:** Sidebar menu rõ ràng, bảng màu hiện đại, thanh trạng thái phản hồi từng thao tác, mã màu cho mức xếp loại.

---

## 🏛️ KIẾN TRÚC HỆ THỐNG

Ứng dụng tổ chức theo mô hình **phân lớp chức năng** (Database → Business Logic → UI), tách biệt rõ ràng giữa xử lý dữ liệu, tính toán nghiệp vụ và giao diện:

```mermaid
graph TD
    User([Giáo viên]) <-->|Tương tác & Xem| View[giao_dien.py + các trang - Tkinter UI]
    View <-->|Gọi hàm / Nhận kết quả| Modules[quan_ly_lop / quan_ly_hoc_sinh / quan_ly_diem / thong_ke / xuat_du_lieu]
    Modules <-->|Công thức TT22| Calc[tinh_diem.py - ĐTBmhk, ĐTBmcn, Xếp loại]
    Modules <-->|Truy vấn SQL| DB[(database.py - SQLite: NAM_HOC, HOC_KY, LOAI_DIEM, LOP_HOC, HOC_SINH, BANG_DIEM)]
    Modules <-->|Đọc/Ghi| Excel[openpyxl - File .xlsx]
    Modules <-->|Trực quan hóa| Chart[Matplotlib + Pandas]

    style User fill:#d4ebf2,stroke:#333,stroke-width:2px
    style View fill:#f9f7e8,stroke:#333,stroke-width:2px
    style Modules fill:#ffe6eb,stroke:#333,stroke-width:2px
    style Calc fill:#eafaf1,stroke:#333,stroke-width:2px
    style DB fill:#ece5f7,stroke:#333,stroke-width:2px
    style Excel fill:#e0f7fa,stroke:#333,stroke-width:2px
    style Chart fill:#fff3e0,stroke:#333,stroke-width:2px
```

---

## 📁 CẤU TRÚC THƯ MỤC DỰ ÁN

Mã nguồn được phân tách thành các module chuyên biệt theo chức năng:

```text
tinhoc_score/
├── main.py                  # Entry-point: kiểm tra thư viện, khởi tạo DB, mở cửa sổ chính
├── README.md                # Tài liệu hướng dẫn sử dụng & cài đặt
├── requirements.txt         # Danh sách thư viện phụ thuộc
│
├── database.py              # Kết nối SQLite, tạo bảng, dữ liệu mặc định, hàm dùng chung
├── giao_dien.py             # Khung giao diện chung: sidebar, bảng, nút, combo, hộp thoại nhập
├── tinh_diem.py             # Công thức TT22: ĐTBmhk, ĐTBmcn, xếp loại, định dạng số
│
├── quan_ly_lop.py           # CRUD lớp học + hàm tao_bo_loc_lop() dùng chung
├── quan_ly_hoc_sinh.py      # CRUD học sinh, nhập/tải Excel mẫu
├── quan_ly_diem.py          # Nhập điểm (inline/hộp thoại/Excel), chỉnh hệ số GK-CK
├── thong_ke.py              # Trang chủ + 4 tab thống kê với Matplotlib
├── xuat_du_lieu.py          # Xuất bảng điểm học kỳ & tổng hợp cả năm ra Excel
│
├── tao_file_test.py         # Tạo 2 file Excel mẫu để test nhanh
│
├── data/
│   └── tinhoc_score.db      # Cơ sở dữ liệu SQLite (tự tạo lần đầu chạy)
│
└── exports/                 # Thư mục chứa file Excel xuất ra & file mẫu
    ├── test_danh_sach_hoc_sinh.xlsx
    └── test_diem.xlsx
```

---

## 💻 HƯỚNG DẪN CÀI ĐẶT & KHỞI CHẠY

### 1. Yêu cầu hệ thống

- Máy tính cài sẵn Python 3.9 trở lên.
- Hệ điều hành: Windows / macOS / Linux (khuyến nghị Windows để hiển thị font tốt nhất).

### 2. Cài đặt môi trường ảo và thư viện

Mở Terminal / Command Prompt tại thư mục dự án và thực hiện tuần tự:

**Tạo môi trường ảo:**

```bash
python -m venv venv
```

**Kích hoạt môi trường ảo:**

Trên Windows:

```powershell
.\venv\Scripts\activate
```

Trên macOS/Linux:

```bash
source venv/bin/activate
```

**Cài đặt các thư viện phụ thuộc:**

```bash
pip install openpyxl matplotlib pandas
```

💡 `main.py` sẽ tự kiểm tra thư viện khi khởi chạy và báo cụ thể nếu thiếu gói nào.

### 3. Khởi chạy ứng dụng

```bash
python main.py
```

Lần chạy đầu tiên, chương trình tự tạo thư mục `data/`, `exports/` và file database `data/tinhoc_score.db` với dữ liệu mặc định (2 học kỳ, 3 loại điểm TX/GK/CK, 4 năm học quanh năm hiện tại).

---

## 🧮 CÔNG THỨC TÍNH ĐIỂM (TT22/2021)

**Điểm trung bình môn học kỳ:**

```text
ĐTBmhk = (Tổng ĐĐGtx + 2 × ĐĐGgk + 3 × ĐĐGck) / (Số ĐĐGtx + 5)
```

**Điểm trung bình môn cả năm:**

```text
ĐTBmcn = (ĐTBmhkI + 2 × ĐTBmhkII) / 3
```

### Quy ước quan trọng trong code

- Hệ số mặc định của TX / GK / CK là 1 / 2 / 3, lưu trong bảng `LOAI_DIEM`. Giáo viên có thể đổi qua nút "Cách tính điểm" ở trang Quản lý điểm.
- Chỉ tính ĐTB khi đã có đủ cả GK và CK. Nếu thiếu một trong hai, ĐTB để trống.
- Điểm TX để trống không bị tính là 0. Mẫu số là "Số ĐĐGtx đã nhập + 5".
- Xếp loại theo ngưỡng trong chương trình: Tốt (≥8.0) | Khá (≥6.5) | Đạt (≥5.0) | Chưa đạt (<5.0).

---

## 📂 ĐỊNH DẠNG FILE EXCEL

### 4.1. Danh sách học sinh (trang Quản lý học sinh)

| Cột         | Bắt buộc | Ghi chú                 |
| ----------- | -------- | ----------------------- |
| Mã học sinh | Có       | Duy nhất toàn hệ thống  |
| Họ và tên   | Có       |                         |
| Ngày sinh   | Không    | Định dạng dd/mm/yyyy    |
| Giới tính   | Không    | Nam / Nữ (mặc định Nam) |
| Ghi chú     | Không    |                         |

### 4.2. Bảng điểm (trang Quản lý điểm)

| Cột     | Bắt buộc | Ghi chú                         |
| ------- | -------- | ------------------------------- |
| Mã HS   | Có       | Phải khớp mã đã có trong lớp    |
| Họ tên  | Không    | Chỉ để đối chiếu                |
| TX1…TX4 | Không    | Điểm 0–10, để trống nếu chưa có |
| GK      | Không    | Điểm giữa kỳ 0–10               |
| CK      | Không    | Điểm cuối kỳ 0–10               |

Dùng nút **"Tải file mẫu"** ở mỗi trang để lấy file Excel đúng cấu trúc.

---

## 💡 QUY TRÌNH SỬ DỤNG & MẸO

### Quy trình gợi ý

1. **Quản lý lớp học:** Thêm năm học (nếu cần), sau đó thêm lớp (khối 6–12).
2. **Quản lý học sinh:** Chọn lớp, thêm học sinh thủ công hoặc nhập từ Excel.
3. **Quản lý điểm:** Chọn Năm học / Lớp / Học kỳ rồi tiến hành nhập điểm.
4. **Thống kê – Xếp loại:** Xem phổ điểm, tỷ lệ xếp loại, so sánh lớp và danh sách học sinh giảm điểm.
5. **Xuất dữ liệu:** Xuất bảng điểm học kỳ hoặc bảng tổng hợp cả năm ra thư mục `exports/`.

### Mẹo & thao tác nhanh

- ⌨️ **Nhập điểm trên bảng:** Bấm đúp vào ô điểm → gõ điểm → Enter để lưu và nhảy xuống ô dưới cùng cột; Esc để hủy.
- 🗑️ **Xóa điểm nhanh:** Bấm đúp vào ô → xóa trắng → Enter (điểm sẽ bị xóa khỏi DB).
- 👤 **Nhập cả dòng:** Bấm đúp vào cột Mã HS hoặc Họ tên → mở hộp thoại nhập đủ 6 đầu điểm.
- 🔍 **Tìm kiếm không dấu:** Gõ `nguyen` vẫn tìm ra "Nguyễn Văn An".
- 🎨 **Nhận biết xếp loại:** Dòng có ĐTB ≥ 8.0 hiển thị xanh lá, ĐTB < 5.0 hiển thị đỏ.

---

## 🧪 KIỂM THỬ NHANH

Chạy lệnh:

```bash
python tao_file_test.py
```

Tạo sẵn 2 file trong `exports/`:

- `test_danh_sach_hoc_sinh.xlsx` — 10 HS lớp 10A1 (HS1001 → HS1010).
- `test_diem.xlsx` — điểm 10 HS phủ đủ 4 mức xếp loại (Tốt / Khá / Đạt / Chưa đạt).

### Các bước test

1. Chạy `python main.py`.
2. Vào Quản lý lớp học → thêm năm học hiện tại (nếu chưa có) → thêm lớp 10A1 khối 10.
3. Vào Quản lý học sinh → chọn lớp 10A1 → Nhập từ Excel → chọn `test_danh_sach_hoc_sinh.xlsx`.
4. Vào Quản lý điểm → chọn Năm học / Lớp 10A1 / Học kỳ 1 → Nhập từ Excel → chọn `test_diem.xlsx`.
5. Vào Thống kê – Xếp loại để xem biểu đồ; vào Xuất dữ liệu để xuất file kết quả.

---

## 👥 THÔNG TIN PHÁT TRIỂN

- **Đề tài:** Ứng dụng Quản lý điểm và xếp loại học tập môn Tin học theo Thông tư 22/2021/TT-BGDĐT.
- **Công nghệ:** Python 3.9+ · Tkinter · SQLite · openpyxl · Matplotlib · Pandas.
- **Tác giả:** Lê Việt Tiến, Đỗ Thị Ánh Nguyệt.
- **Nhóm thực hiện:** Nhóm 7 (lớp DH10ST01A).
- **Năm thực hiện:** 2026 – 2027.
