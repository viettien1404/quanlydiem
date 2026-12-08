# -*- coding: utf-8 -*-
"""
FILE: xuat_du_lieu.py
CHỨC NĂNG: Xuất bảng điểm và xếp loại ra Excel (đề tài TT22).
"""

import openpyxl
from tkinter import filedialog

import database
import giao_dien
import quan_ly_lop
import quan_ly_diem
import tinh_diem

tt = {}


def xuat_bang_diem(lop_id, hoc_ky_id, nam_hoc_id, duong_dan):
    ten_lop = database.lay_ten_theo_id("LOP_HOC", "ten_lop", lop_id)
    ten_ky = database.lay_ten_theo_id("HOC_KY", "ten", hoc_ky_id)
    ten_nam = database.lay_ten_theo_id("NAM_HOC", "ten", nam_hoc_id)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bang diem"

    ws.append(["Lớp: " + ten_lop, "Năm học: " + ten_nam, ten_ky])
    ws.append(["Mã HS", "Họ tên", "TX1", "TX2", "TX3", "TX4",
               "GK", "CK", "ĐTBmhk", "Xếp loại"])

    for dong in quan_ly_diem.lay_bang_diem_lop(lop_id, hoc_ky_id, nam_hoc_id):
        cd = tinh_diem.dinh_dang_diem
        ws.append([
            dong["ma_hs"], dong["ho_ten"],
            cd(dong["tx"][0]), cd(dong["tx"][1]),
            cd(dong["tx"][2]), cd(dong["tx"][3]),
            cd(dong["gk"]), cd(dong["ck"]),
            tinh_diem.dinh_dang_dtb(dong["dtb"]),
            dong["xep_loai"],
        ])
    for cot in "ABCDEFGHIJ":
        ws.column_dimensions[cot].width = 12
    wb.save(duong_dan)
    return True, "Đã xuất: " + duong_dan


def xuat_tong_hop_ca_nam(lop_id, nam_hoc_id, duong_dan):
    """Xuất bảng tổng hợp ĐTBmcn cả năm cho tất cả HS của lớp."""
    ds_ky = database.lay_ds_hoc_ky()
    if len(ds_ky) < 2:
        return False, "Chưa có đủ 2 học kỳ"
    hk1_id, hk2_id = ds_ky[0][0], ds_ky[1][0]

    ten_lop = database.lay_ten_theo_id("LOP_HOC", "ten_lop", lop_id)
    ten_nam = database.lay_ten_theo_id("NAM_HOC", "ten", nam_hoc_id)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tong hop ca nam"
    ws.append(["Lớp: " + ten_lop, "Năm học: " + ten_nam])
    ws.append(["Mã HS", "Họ tên", "ĐTBmhkI", "ĐTBmhkII", "ĐTBmcn", "Xếp loại CN"])

    ds_hs = database.lay_du_lieu(
        "SELECT id, ma_hs, ho_ten FROM HOC_SINH WHERE lop_id = ?", (lop_id,))
    ds_hs.sort(key=lambda r: database.khoa_sap_xep_ten(r[2]))

    for hs_id, ma_hs, ho_ten in ds_hs:
        d1 = quan_ly_diem.lay_dtb_hoc_sinh(hs_id, hk1_id, nam_hoc_id)
        d2 = quan_ly_diem.lay_dtb_hoc_sinh(hs_id, hk2_id, nam_hoc_id)
        dcn = tinh_diem.tinh_dtb_ca_nam(d1, d2)
        ws.append([
            ma_hs, ho_ten,
            tinh_diem.dinh_dang_dtb(d1),
            tinh_diem.dinh_dang_dtb(d2),
            tinh_diem.dinh_dang_dtb(dcn),
            tinh_diem.xep_loai(dcn),
        ])
    for cot in "ABCDEF":
        ws.column_dimensions[cot].width = 14
    wb.save(duong_dan)
    return True, "Đã xuất: " + duong_dan


# =====================================================================
# GIAO DIỆN
# =====================================================================
def hien_thi(khung):
    giao_dien.tao_tieu_de(khung, "Xuất dữ liệu ra Excel")

    hang_loc = giao_dien.tao_khung_ngang(khung)
    tt["bo_loc"] = quan_ly_lop.tao_bo_loc_lop(hang_loc, cap_nhat_thong_tin)

    # Khung thông tin tóm tắt lớp đang chọn
    khung_tt = giao_dien.tao_khung_ngang(khung)
    tt["nhan_thong_tin"] = giao_dien.tao_nhan(khung_tt, "")
    tt["nhan_thong_tin"].pack(side="left")

    hang_nut = giao_dien.tao_khung_ngang(khung)
    giao_dien.tao_nut(hang_nut, "Xuất bảng điểm học kỳ",
                      bam_xuat_bang_diem, giao_dien.MAU_XANH).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Xuất tổng hợp cả năm",
                      bam_xuat_ca_nam, giao_dien.MAU_XANH_LA).pack(side="left", padx=3)

    # Bảng xem trước
    cac_cot = [
        ("ma_hs", "Mã HS", 90, "center"),
        ("ho_ten", "Họ và tên", 200, "w"),
        ("tx1", "TX1", 55, "center"),
        ("tx2", "TX2", 55, "center"),
        ("tx3", "TX3", 55, "center"),
        ("tx4", "TX4", 55, "center"),
        ("gk", "GK", 60, "center"),
        ("ck", "CK", 60, "center"),
        ("dtb", "ĐTBmhk", 80, "center"),
        ("xep_loai", "Xếp loại", 100, "center"),
    ]
    tt["bang"] = giao_dien.tao_bang(khung, cac_cot)

    giao_dien.tao_nhan(
        khung,
        "Chọn lớp và học kỳ ở bộ lọc, sau đó bấm nút để xuất file Excel tương ứng."
    ).pack(anchor="w")

    cap_nhat_thong_tin()


def cap_nhat_thong_tin():
    lop_id, hoc_ky_id, nam_hoc_id = quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])
    giao_dien.xoa_bang(tt["bang"])

    if lop_id is None:
        tt["nhan_thong_tin"].config(text="Vui lòng chọn một lớp cụ thể.")
        return

    ten_lop = database.lay_ten_theo_id("LOP_HOC", "ten_lop", lop_id)
    ten_nam = database.lay_ten_theo_id("NAM_HOC", "ten", nam_hoc_id)
    ten_ky = database.lay_ten_theo_id("HOC_KY", "ten", hoc_ky_id)
    tt["nhan_thong_tin"].config(
        text="Đang xem: Lớp " + ten_lop + " — " + ten_ky + " — Năm học " + ten_nam)

    if hoc_ky_id is None:
        return

    for dong in quan_ly_diem.lay_bang_diem_lop(lop_id, hoc_ky_id, nam_hoc_id):
        cd = tinh_diem.dinh_dang_diem
        tt["bang"].insert("", "end", values=(
            dong["ma_hs"], dong["ho_ten"],
            cd(dong["tx"][0]), cd(dong["tx"][1]),
            cd(dong["tx"][2]), cd(dong["tx"][3]),
            cd(dong["gk"]), cd(dong["ck"]),
            tinh_diem.dinh_dang_dtb(dong["dtb"]),
            dong["xep_loai"],
        ))


def bam_xuat_bang_diem():
    lop_id, hoc_ky_id, nam_hoc_id = quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])
    if lop_id is None or hoc_ky_id is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn lớp và học kỳ cụ thể trước.")
        return

    ten_lop = database.lay_ten_theo_id("LOP_HOC", "ma_lop", lop_id)
    ten_ky = database.lay_ten_theo_id("HOC_KY", "ten", hoc_ky_id)
    ten_file = "bang_diem_" + ten_lop + "_" + ten_ky.replace(" ", "") + ".xlsx"

    duong_dan = filedialog.asksaveasfilename(
        title="Lưu file bảng điểm",
        defaultextension=".xlsx",
        initialdir=database.THU_MUC_EXPORTS,
        initialfile=ten_file,
        filetypes=[("Excel", "*.xlsx")])
    if duong_dan == "":
        return

    try:
        thanh_cong, thong_bao = xuat_bang_diem(lop_id, hoc_ky_id, nam_hoc_id, duong_dan)
        if thanh_cong:
            giao_dien.thong_bao_thanh_cong(thong_bao)
        else:
            giao_dien.thong_bao_loi(thong_bao)
    except Exception as loi:
        giao_dien.thong_bao_loi("Lỗi xuất file: " + str(loi))


def bam_xuat_ca_nam():
    lop_id, hoc_ky_id, nam_hoc_id = quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])
    if lop_id is None or nam_hoc_id is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn lớp và năm học cụ thể trước.")
        return

    ten_lop = database.lay_ten_theo_id("LOP_HOC", "ma_lop", lop_id)
    ten_file = "tong_hop_ca_nam_" + ten_lop + ".xlsx"

    duong_dan = filedialog.asksaveasfilename(
        title="Lưu file tổng hợp cả năm",
        defaultextension=".xlsx",
        initialdir=database.THU_MUC_EXPORTS,
        initialfile=ten_file,
        filetypes=[("Excel", "*.xlsx")])
    if duong_dan == "":
        return

    try:
        thanh_cong, thong_bao = xuat_tong_hop_ca_nam(lop_id, nam_hoc_id, duong_dan)
        if thanh_cong:
            giao_dien.thong_bao_thanh_cong(thong_bao)
        else:
            giao_dien.thong_bao_loi(thong_bao)
    except Exception as loi:
        giao_dien.thong_bao_loi("Lỗi xuất file: " + str(loi))