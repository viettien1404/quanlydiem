# -*- coding: utf-8 -*-
"""
FILE: main.py
CHỨC NĂNG: Điểm bắt đầu của phần mềm TINHOC SCORE.
Đề tài: Quản lý điểm và xếp loại học tập theo Thông tư 22/2021/TT-BGDĐT.

Cách chạy:  python main.py
"""

import sys


def kiem_tra_thu_vien():
    """Kiểm tra đã cài đủ thư viện chưa. Thiếu thì hướng dẫn cài."""
    ds_thieu = []
    for ten_thu_vien in ["openpyxl", "matplotlib", "pandas"]:
        try:
            __import__(ten_thu_vien)
        except ImportError:
            ds_thieu.append(ten_thu_vien)
    if len(ds_thieu) > 0:
        print("Chưa cài thư viện: " + ", ".join(ds_thieu))
        print("Hãy mở Command Prompt và chạy:")
        print("    pip install " + " ".join(ds_thieu))
        input("Nhấn Enter để thoát...")
        sys.exit(1)


def bat_do_net_man_hinh():
    """Giúp chữ rõ nét trên Windows (nếu lỗi thì bỏ qua)."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main():
    kiem_tra_thu_vien()
    bat_do_net_man_hinh()

    # Import sau khi đã kiểm tra thư viện
    import database
    import giao_dien
    import thong_ke
    import quan_ly_lop
    import quan_ly_hoc_sinh
    import quan_ly_diem
    import xuat_du_lieu

    # Tạo thư mục + database lần đầu
    database.khoi_tao_database()

    cua_so = giao_dien.tao_cua_so_chinh()

    # Menu bên trái: chỉ các mục thuộc đề tài
    ds_trang = [
        ("Trang chủ", thong_ke.hien_thi_trang_chu),
        ("Quản lý lớp học", quan_ly_lop.hien_thi),
        ("Quản lý học sinh", quan_ly_hoc_sinh.hien_thi),
        ("Quản lý điểm", quan_ly_diem.hien_thi),
        ("Thống kê - Xếp loại", thong_ke.hien_thi_thong_ke),
        ("Xuất dữ liệu", xuat_du_lieu.hien_thi),
    ]
    giao_dien.xay_dung_giao_dien(cua_so, ds_trang)
    giao_dien.hien_trang("Trang chủ")
    cua_so.mainloop()


if __name__ == "__main__":
    main()