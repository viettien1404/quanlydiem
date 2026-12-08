# -*- coding: utf-8 -*-
"""
FILE: tao_file_test.py
CHỨC NĂNG: Tạo sẵn 2 file Excel mẫu để test phần mềm.
Chạy 1 lần: python tao_file_test.py
"""

import os
import openpyxl

THU_MUC = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(THU_MUC, "exports"), exist_ok=True)


# =====================================================================
# FILE 1: Danh sách học sinh (dùng cho trang Quản lý học sinh)
# =====================================================================
def tao_file_hoc_sinh():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Danh sach hoc sinh"

    # Dòng tiêu đề
    ws.append(["Mã học sinh", "Họ và tên", "Ngày sinh", "Giới tính", "Ghi chú"])

    # 10 học sinh mẫu lớp 10A1
    ds = [
        ["HS1001", "Nguyễn Văn An",      "15/03/2010", "Nam", ""],
        ["HS1002", "Trần Thị Bình",      "02/09/2010", "Nữ",  ""],
        ["HS1003", "Lê Hoàng Cường",     "21/11/2010", "Nam", ""],
        ["HS1004", "Phạm Thị Dung",      "07/04/2010", "Nữ",  ""],
        ["HS1005", "Hoàng Văn Đức",      "19/06/2010", "Nam", ""],
        ["HS1006", "Vũ Thị Hoa",         "30/01/2010", "Nữ",  ""],
        ["HS1007", "Đặng Minh Khang",    "12/08/2010", "Nam", ""],
        ["HS1008", "Bùi Thị Lan",        "25/12/2010", "Nữ",  ""],
        ["HS1009", "Ngô Quang Minh",     "03/05/2010", "Nam", ""],
        ["HS1010", "Đỗ Thị Ngọc",        "08/10/2010", "Nữ",  ""],
    ]
    for dong in ds:
        ws.append(dong)

    # Chỉnh độ rộng cột
    for cot, rong in [("A", 16), ("B", 28), ("C", 14), ("D", 12), ("E", 25)]:
        ws.column_dimensions[cot].width = rong

    duong_dan = os.path.join(THU_MUC, "exports", "test_danh_sach_hoc_sinh.xlsx")
    wb.save(duong_dan)
    print("✅ Đã tạo:", duong_dan)


# =====================================================================
# FILE 2: Điểm (dùng cho trang Quản lý điểm)
# =====================================================================
def tao_file_diem():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Diem"

    # Dòng tiêu đề
    ws.append(["Mã HS", "Họ tên", "TX1", "TX2", "TX3", "TX4",
               "GK", "CK"])

    # Điểm mẫu cho 10 HS — đa dạng mức điểm để test xếp loại
    ds = [
        # Tốt (>=8.0)
        ["HS1001", "Nguyễn Văn An",   9, 8, 9, 8,  9,   9],
        ["HS1002", "Trần Thị Bình",   8, 9, 8, 8,  8.5, 9],
        ["HS1003", "Lê Hoàng Cường",  7, 8, 9, 8,  8,   9],
        # Khá (6.5 - 7.9)
        ["HS1004", "Phạm Thị Dung",   7, 7, 8, 7,  7,   8],
        ["HS1005", "Hoàng Văn Đức",   6, 7, 7, 8,  7,   7.5],
        ["HS1006", "Vũ Thị Hoa",      8, 7, 6, 7,  7,   7],
        # Đạt (5.0 - 6.4)
        ["HS1007", "Đặng Minh Khang", 6, 5, 6, 5,  6,   6],
        ["HS1008", "Bùi Thị Lan",     5, 6, 5, 6,  5.5, 6],
        # Chưa đạt (<5.0)
        ["HS1009", "Ngô Quang Minh",  4, 5, 4, 5,  4,   4.5],
        ["HS1010", "Đỗ Thị Ngọc",     3, 4, 3, 4,  4,   3.5],
    ]
    for dong in ds:
        ws.append(dong)

    for cot, rong in [("A", 10), ("B", 22), ("C", 7), ("D", 7),
                      ("E", 7), ("F", 7), ("G", 8), ("H", 8)]:
        ws.column_dimensions[cot].width = rong

    duong_dan = os.path.join(THU_MUC, "exports", "test_diem.xlsx")
    wb.save(duong_dan)
    print("✅ Đã tạo:", duong_dan)


# =====================================================================
# Chạy
# =====================================================================
if __name__ == "__main__":
    tao_file_hoc_sinh()
    tao_file_diem()
    print("\n🎉 Xong! 2 file Excel đã được tạo trong thư mục exports/")
    print("   → Mở thư mục D:\\phan_mem_diem\\exports\\ để lấy file.")