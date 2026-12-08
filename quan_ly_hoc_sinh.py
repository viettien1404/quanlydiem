# -*- coding: utf-8 -*-
"""
FILE: quan_ly_hoc_sinh.py
CHỨC NĂNG: Quản lý học sinh (thêm, sửa, xóa, tìm kiếm, nhập Excel).
"""

import datetime
import sqlite3
from tkinter import filedialog

import openpyxl

import database
import giao_dien
import quan_ly_lop

tt = {}


# -------- Xử lý dữ liệu --------
def lay_ds_hoc_sinh(lop_id=None, nam_hoc_id=None, tu_khoa=""):
    sql = """
        SELECT h.id, h.ma_hs, h.ho_ten, h.ngay_sinh, h.gioi_tinh,
               l.ten_lop, n.ten, h.ghi_chu
        FROM HOC_SINH h
        JOIN LOP_HOC l ON l.id = h.lop_id
        JOIN NAM_HOC n ON n.id = l.nam_hoc_id
    """
    dieu_kien = []
    tham_so = []
    if lop_id is not None:
        dieu_kien.append("h.lop_id = ?")
        tham_so.append(lop_id)
    if nam_hoc_id is not None:
        dieu_kien.append("l.nam_hoc_id = ?")
        tham_so.append(nam_hoc_id)
    if len(dieu_kien) > 0:
        sql = sql + " WHERE " + " AND ".join(dieu_kien)

    ds_tat_ca = database.lay_du_lieu(sql, tuple(tham_so))

    ket_qua = []
    for dong in ds_tat_ca:
        if database.khop_tu_khoa(tu_khoa, [dong[1], dong[2], dong[5]]):
            ket_qua.append(dong)
    ket_qua.sort(key=lambda dong: (dong[6], dong[5], database.khoa_sap_xep_ten(dong[2])))
    return ket_qua


def lay_hoc_sinh_theo_id(hoc_sinh_id):
    ket_qua = database.lay_du_lieu(
        "SELECT id, ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id, ghi_chu FROM HOC_SINH WHERE id = ?",
        (hoc_sinh_id,))
    if len(ket_qua) == 0:
        return None
    return ket_qua[0]


def kiem_tra_ngay_sinh(chu):
    chu = chu.strip()
    if chu == "":
        return True, ""
    try:
        ngay = datetime.datetime.strptime(chu, "%d/%m/%Y")
    except ValueError:
        return False, "Ngày sinh phải có dạng ngày/tháng/năm, ví dụ 25/03/2012"
    if ngay.date() > datetime.date.today():
        return False, "Ngày sinh không được ở tương lai"
    return True, ngay.strftime("%d/%m/%Y")


def kiem_tra_hoc_sinh(ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id):
    if ma_hs == "":
        return False, "Chưa nhập mã học sinh"
    if ho_ten == "":
        return False, "Chưa nhập họ và tên"
    if gioi_tinh not in ["Nam", "Nữ"]:
        return False, "Giới tính phải là Nam hoặc Nữ"
    if lop_id is None:
        return False, "Chưa chọn lớp"
    return kiem_tra_ngay_sinh(ngay_sinh)


def them_hoc_sinh(ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id, ghi_chu):
    ma_hs = ma_hs.strip()
    ho_ten = " ".join(ho_ten.split())
    hop_le, ket_qua = kiem_tra_hoc_sinh(ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id)
    if not hop_le:
        return False, ket_qua
    try:
        database.chay_lenh(
            """INSERT INTO HOC_SINH (ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id, ghi_chu)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (ma_hs, ho_ten, ket_qua, gioi_tinh, lop_id, ghi_chu.strip()))
    except sqlite3.IntegrityError:
        return False, "Mã học sinh " + ma_hs + " đã tồn tại"
    return True, "Đã thêm học sinh " + ho_ten


def sua_hoc_sinh(hoc_sinh_id, ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id, ghi_chu):
    ma_hs = ma_hs.strip()
    ho_ten = " ".join(ho_ten.split())
    hop_le, ket_qua = kiem_tra_hoc_sinh(ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id)
    if not hop_le:
        return False, ket_qua
    try:
        database.chay_lenh(
            """UPDATE HOC_SINH SET ma_hs = ?, ho_ten = ?, ngay_sinh = ?, gioi_tinh = ?,
               lop_id = ?, ghi_chu = ? WHERE id = ?""",
            (ma_hs, ho_ten, ket_qua, gioi_tinh, lop_id, ghi_chu.strip(), hoc_sinh_id))
    except sqlite3.IntegrityError:
        return False, "Mã học sinh " + ma_hs + " đã tồn tại"
    return True, "Đã cập nhật học sinh " + ho_ten


def xoa_hoc_sinh(hoc_sinh_id):
    try:
        database.chay_lenh("DELETE FROM HOC_SINH WHERE id = ?", (hoc_sinh_id,))
    except sqlite3.Error as loi:
        return False, "Không xóa được: " + str(loi)
    return True, "Đã xóa học sinh"


def chuyen_o_excel_thanh_chu(gia_tri):
    if gia_tri is None:
        return ""
    if isinstance(gia_tri, (datetime.datetime, datetime.date)):
        return gia_tri.strftime("%d/%m/%Y")
    if isinstance(gia_tri, float) and gia_tri == int(gia_tri):
        return str(int(gia_tri))
    return str(gia_tri).strip()


def nhap_tu_excel(duong_dan_file, lop_id):
    so_da_them = 0
    ds_loi = []
    try:
        file_excel = openpyxl.load_workbook(duong_dan_file, data_only=True)
    except Exception as loi:
        return 0, ["Không mở được file Excel: " + str(loi)]

    so_dong = 1
    for dong in file_excel.active.iter_rows(min_row=2, values_only=True):
        so_dong = so_dong + 1
        cac_o = list(dong) + [None] * 5
        ma_hs = chuyen_o_excel_thanh_chu(cac_o[0])
        ho_ten = chuyen_o_excel_thanh_chu(cac_o[1])
        ngay_sinh = chuyen_o_excel_thanh_chu(cac_o[2])
        gioi_tinh = chuyen_o_excel_thanh_chu(cac_o[3])
        ghi_chu = chuyen_o_excel_thanh_chu(cac_o[4])

        if ma_hs == "" and ho_ten == "":
            continue

        if gioi_tinh.lower() in ["nam", "m", "male"]:
            gioi_tinh = "Nam"
        elif gioi_tinh.lower() in ["nữ", "nu", "f", "female"]:
            gioi_tinh = "Nữ"
        elif gioi_tinh == "":
            gioi_tinh = "Nam"

        thanh_cong, thong_bao = them_hoc_sinh(ma_hs, ho_ten, ngay_sinh, gioi_tinh, lop_id, ghi_chu)
        if thanh_cong:
            so_da_them = so_da_them + 1
        else:
            ds_loi.append("Dòng " + str(so_dong) + ": " + thong_bao)
    return so_da_them, ds_loi


def tao_file_excel_mau(duong_dan_file):
    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Danh sach hoc sinh"
        ws.append(["Mã học sinh", "Họ và tên", "Ngày sinh", "Giới tính", "Ghi chú"])
        ws.append(["HS0001", "Nguyễn Văn An", "15/03/2012", "Nam", ""])
        ws.append(["HS0002", "Trần Thị Bình", "02/09/2012", "Nữ", ""])
        for cot, rong in [("A", 16), ("B", 28), ("C", 14), ("D", 12), ("E", 30)]:
            ws.column_dimensions[cot].width = rong
        wb.save(duong_dan_file)
    except Exception as loi:
        return False, "Không tạo được file mẫu: " + str(loi)
    return True, "Đã tạo file mẫu: " + duong_dan_file


# -------- Giao diện --------
def hien_thi(khung):
    giao_dien.tao_tieu_de(khung, "Quản lý học sinh")

    hang_loc = giao_dien.tao_khung_ngang(khung)
    tt["bo_loc"] = quan_ly_lop.tao_bo_loc_lop(hang_loc, tai_bang, co_hoc_ky=False, co_tat_ca=True)

    hang_nut = giao_dien.tao_khung_ngang(khung)
    tt["o_tim"] = giao_dien.tao_o_tim_kiem(hang_nut, tai_bang)
    giao_dien.tao_nut(hang_nut, "Thêm học sinh", bam_them, giao_dien.MAU_XANH_LA).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Sửa", bam_sua).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Xóa", bam_xoa, giao_dien.MAU_DO).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Nhập từ Excel", bam_nhap_excel, giao_dien.MAU_CAM).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Tải file mẫu", bam_tai_file_mau, "#78909C").pack(side="left", padx=3)

    cac_cot = [
        ("ma_hs", "Mã HS", 100, "center"),
        ("ho_ten", "Họ và tên", 220, "w"),
        ("ngay_sinh", "Ngày sinh", 100, "center"),
        ("gioi_tinh", "Giới tính", 80, "center"),
        ("lop", "Lớp", 130, "center"),
        ("nam_hoc", "Năm học", 100, "center"),
        ("ghi_chu", "Ghi chú", 240, "w"),
    ]
    tt["bang"] = giao_dien.tao_bang(khung, cac_cot)
    tt["bang"].bind("<Double-1>", lambda e: bam_sua())
    tt["nhan_so_luong"] = giao_dien.tao_nhan(khung, "")
    tt["nhan_so_luong"].pack(anchor="w")
    tai_bang()


def tai_bang():
    bang = tt["bang"]
    giao_dien.xoa_bang(bang)
    lop_id, hoc_ky_id, nam_hoc_id = quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])
    tu_khoa = tt["o_tim"].get()
    ds = lay_ds_hoc_sinh(lop_id, nam_hoc_id, tu_khoa)
    for dong in ds:
        bang.insert("", "end", iid=str(dong[0]), values=(
            dong[1], dong[2], dong[3], dong[4], dong[5], dong[6], dong[7]))
    tt["nhan_so_luong"].config(text="Tổng số: " + str(len(ds)) + " học sinh")


def lay_ds_ten_lop_hien_tai():
    nam_hoc_id = giao_dien.lay_id_combo(tt["bo_loc"]["nam_hoc"])
    return quan_ly_lop.lay_ds_lop_cho_combo(nam_hoc_id)


def tim_id_lop(ten_hien_thi):
    for lop_id, ten in lay_ds_ten_lop_hien_tai():
        if ten == ten_hien_thi:
            return lop_id
    return None


def cac_truong_hoc_sinh():
    ds_ten_lop = [ten for _, ten in lay_ds_ten_lop_hien_tai()]
    return [
        ("ma_hs", "Mã học sinh:", "text", None),
        ("ho_ten", "Họ và tên:", "text", None),
        ("ngay_sinh", "Ngày sinh (dd/mm/yyyy):", "text", None),
        ("gioi_tinh", "Giới tính:", "combo", ["Nam", "Nữ"]),
        ("lop", "Lớp:", "combo", ds_ten_lop),
        ("ghi_chu", "Ghi chú:", "text", None),
    ]


def luu_hoc_sinh_moi(gia_tri):
    return them_hoc_sinh(gia_tri["ma_hs"], gia_tri["ho_ten"], gia_tri["ngay_sinh"],
                         gia_tri["gioi_tinh"], tim_id_lop(gia_tri["lop"]), gia_tri["ghi_chu"])


def luu_hoc_sinh_sua(gia_tri):
    return sua_hoc_sinh(tt["hs_dang_sua"], gia_tri["ma_hs"], gia_tri["ho_ten"],
                        gia_tri["ngay_sinh"], gia_tri["gioi_tinh"],
                        tim_id_lop(gia_tri["lop"]), gia_tri["ghi_chu"])


def bam_them():
    if len(lay_ds_ten_lop_hien_tai()) == 0:
        giao_dien.thong_bao_canh_bao("Năm học này chưa có lớp. Hãy tạo lớp trước.")
        return
    gia_tri_dau = {"gioi_tinh": "Nam"}
    lop_id = giao_dien.lay_id_combo(tt["bo_loc"]["lop"])
    for lop_trong_ds, ten in lay_ds_ten_lop_hien_tai():
        if lop_trong_ds == lop_id:
            gia_tri_dau["lop"] = ten
    if giao_dien.hop_thoai_nhap("Thêm học sinh", cac_truong_hoc_sinh(), gia_tri_dau, luu_hoc_sinh_moi):
        tai_bang()


def bam_sua():
    dong_chon = giao_dien.lay_dong_chon(tt["bang"])
    if dong_chon is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một học sinh trong bảng trước.")
        return
    hoc_sinh = lay_hoc_sinh_theo_id(int(dong_chon))
    if hoc_sinh is None:
        tai_bang()
        return
    tt["hs_dang_sua"] = hoc_sinh[0]
    gia_tri_dau = {"ma_hs": hoc_sinh[1], "ho_ten": hoc_sinh[2], "ngay_sinh": hoc_sinh[3],
                   "gioi_tinh": hoc_sinh[4], "ghi_chu": hoc_sinh[6]}
    for lop_id, ten in lay_ds_ten_lop_hien_tai():
        if lop_id == hoc_sinh[5]:
            gia_tri_dau["lop"] = ten
    if giao_dien.hop_thoai_nhap("Sửa thông tin học sinh", cac_truong_hoc_sinh(),
                                gia_tri_dau, luu_hoc_sinh_sua):
        tai_bang()


def bam_xoa():
    dong_chon = giao_dien.lay_dong_chon(tt["bang"])
    if dong_chon is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một học sinh trong bảng trước.")
        return
    hoc_sinh = lay_hoc_sinh_theo_id(int(dong_chon))
    if hoc_sinh is None:
        tai_bang()
        return
    if not giao_dien.hoi_xac_nhan("Xóa học sinh " + hoc_sinh[2] + "?\n"
                                   "Toàn bộ điểm của HS này cũng bị xóa."):
        return
    thanh_cong, thong_bao = xoa_hoc_sinh(hoc_sinh[0])
    if thanh_cong:
        giao_dien.thong_bao_thanh_cong(thong_bao)
        tai_bang()
    else:
        giao_dien.thong_bao_loi(thong_bao)


def bam_nhap_excel():
    lop_id = giao_dien.lay_id_combo(tt["bo_loc"]["lop"])
    if lop_id is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một lớp cụ thể ở bộ lọc phía trên.")
        return
    duong_dan = filedialog.askopenfilename(
        title="Chọn file Excel danh sách học sinh",
        filetypes=[("Excel", "*.xlsx *.xlsm"), ("Tất cả", "*.*")])
    if duong_dan == "":
        return
    so_da_them, ds_loi = nhap_tu_excel(duong_dan, lop_id)
    noi_dung = "Đã nhập " + str(so_da_them) + " học sinh."
    if len(ds_loi) > 0:
        noi_dung = noi_dung + "\nCó " + str(len(ds_loi)) + " dòng lỗi:\n" + "\n".join(ds_loi[:10])
        giao_dien.thong_bao_canh_bao(noi_dung)
    else:
        giao_dien.thong_bao_thanh_cong(noi_dung)
    tai_bang()


def bam_tai_file_mau():
    duong_dan = filedialog.asksaveasfilename(
        title="Lưu file Excel mẫu", defaultextension=".xlsx",
        initialdir=database.THU_MUC_EXPORTS, initialfile="mau_danh_sach_hoc_sinh.xlsx",
        filetypes=[("Excel", "*.xlsx")])
    if duong_dan == "":
        return
    thanh_cong, thong_bao = tao_file_excel_mau(duong_dan)
    if thanh_cong:
        giao_dien.thong_bao_thanh_cong(thong_bao)
    else:
        giao_dien.thong_bao_loi(thong_bao)