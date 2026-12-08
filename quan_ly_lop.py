# -*- coding: utf-8 -*-
"""
FILE: quan_ly_lop.py
CHỨC NĂNG: Quản lý lớp học + hàm tao_bo_loc_lop() dùng chung.
"""

import sqlite3
import database
import giao_dien

tt = {}


# -------- Xử lý dữ liệu --------
def lay_ds_lop(tu_khoa="", nam_hoc_id=None):
    sql = """
        SELECT l.id, l.ma_lop, l.ten_lop, l.khoi, n.ten, l.ghi_chu,
               (SELECT COUNT(*) FROM HOC_SINH h WHERE h.lop_id = l.id)
        FROM LOP_HOC l
        JOIN NAM_HOC n ON n.id = l.nam_hoc_id
    """
    tham_so = ()
    if nam_hoc_id is not None:
        sql = sql + " WHERE l.nam_hoc_id = ?"
        tham_so = (nam_hoc_id,)
    sql = sql + " ORDER BY n.ten DESC, l.khoi, l.ma_lop"

    ket_qua = []
    for dong in database.lay_du_lieu(sql, tham_so):
        if database.khop_tu_khoa(tu_khoa, [dong[1], dong[2], dong[4], dong[5]]):
            ket_qua.append(dong)
    return ket_qua


def lay_lop_theo_id(lop_id):
    ket_qua = database.lay_du_lieu(
        """SELECT l.id, l.ma_lop, l.ten_lop, l.khoi, n.ten, l.ghi_chu
           FROM LOP_HOC l JOIN NAM_HOC n ON n.id = l.nam_hoc_id
           WHERE l.id = ?""", (lop_id,))
    if len(ket_qua) == 0:
        return None
    return ket_qua[0]


def lay_ds_lop_cho_combo(nam_hoc_id):
    ket_qua = []
    for dong in lay_ds_lop("", nam_hoc_id):
        ket_qua.append((dong[0], dong[1] + " - " + dong[2]))
    return ket_qua


def kiem_tra_lop(ma_lop, ten_lop, khoi_text):
    if ma_lop == "":
        return False, "Chưa nhập mã lớp"
    if ten_lop == "":
        return False, "Chưa nhập tên lớp"
    if not khoi_text.isdigit():
        return False, "Khối phải là số từ 6 đến 12"
    khoi = int(khoi_text)
    if khoi < 6 or khoi > 12:
        return False, "Khối phải là số từ 6 đến 12"
    return True, khoi


def them_lop(ma_lop, ten_lop, khoi_text, nam_hoc_id, ghi_chu):
    ma_lop = ma_lop.strip()
    ten_lop = ten_lop.strip()
    hop_le, ket_qua = kiem_tra_lop(ma_lop, ten_lop, khoi_text.strip())
    if not hop_le:
        return False, ket_qua
    if nam_hoc_id is None:
        return False, "Chưa chọn năm học"
    try:
        database.chay_lenh(
            "INSERT INTO LOP_HOC (ma_lop, ten_lop, khoi, nam_hoc_id, ghi_chu) VALUES (?, ?, ?, ?, ?)",
            (ma_lop, ten_lop, ket_qua, nam_hoc_id, ghi_chu.strip()))
    except sqlite3.IntegrityError:
        return False, "Mã lớp " + ma_lop + " đã tồn tại trong năm học này"
    return True, "Đã thêm lớp " + ten_lop


def sua_lop(lop_id, ma_lop, ten_lop, khoi_text, nam_hoc_id, ghi_chu):
    ma_lop = ma_lop.strip()
    ten_lop = ten_lop.strip()
    hop_le, ket_qua = kiem_tra_lop(ma_lop, ten_lop, khoi_text.strip())
    if not hop_le:
        return False, ket_qua
    if nam_hoc_id is None:
        return False, "Chưa chọn năm học"
    try:
        database.chay_lenh(
            """UPDATE LOP_HOC SET ma_lop = ?, ten_lop = ?, khoi = ?, nam_hoc_id = ?, ghi_chu = ?
               WHERE id = ?""",
            (ma_lop, ten_lop, ket_qua, nam_hoc_id, ghi_chu.strip(), lop_id))
    except sqlite3.IntegrityError:
        return False, "Mã lớp " + ma_lop + " đã tồn tại trong năm học này"
    return True, "Đã cập nhật lớp " + ten_lop


def xoa_lop(lop_id):
    try:
        database.chay_lenh("DELETE FROM LOP_HOC WHERE id = ?", (lop_id,))
    except sqlite3.Error as loi:
        return False, "Không xóa được lớp: " + str(loi)
    return True, "Đã xóa lớp"


# -------- Bộ lọc dùng chung --------
def cap_nhat_ds_lop(bo_loc):
    nam_hoc_id = giao_dien.lay_id_combo(bo_loc["nam_hoc"])
    ds_lop = lay_ds_lop_cho_combo(nam_hoc_id)
    if bo_loc["co_tat_ca"]:
        ds_lop = [(None, "Tất cả các lớp")] + ds_lop
    giao_dien.dat_ds_combo(bo_loc["lop"], ds_lop)


def tao_bo_loc_lop(khung, ham_thay_doi, co_hoc_ky=True, co_tat_ca=False):
    bo_loc = {"co_tat_ca": co_tat_ca, "hoc_ky": None}

    giao_dien.tao_nhan(khung, "Năm học:", True).pack(side="left", padx=(0, 5))
    o_nam_hoc = giao_dien.tao_combo(khung, database.lay_ds_nam_hoc(), 11)
    o_nam_hoc.pack(side="left", padx=(0, 15))
    giao_dien.chon_id_combo(o_nam_hoc, database.lay_id_nam_hoc_hien_tai())
    bo_loc["nam_hoc"] = o_nam_hoc

    giao_dien.tao_nhan(khung, "Lớp:", True).pack(side="left", padx=(0, 5))
    o_lop = giao_dien.tao_combo(khung, [], 22)
    o_lop.pack(side="left", padx=(0, 15))
    bo_loc["lop"] = o_lop

    if co_hoc_ky:
        giao_dien.tao_nhan(khung, "Học kỳ:", True).pack(side="left", padx=(0, 5))
        o_hoc_ky = giao_dien.tao_combo(khung, database.lay_ds_hoc_ky(), 10)
        o_hoc_ky.pack(side="left", padx=(0, 15))
        bo_loc["hoc_ky"] = o_hoc_ky
        o_hoc_ky.bind("<<ComboboxSelected>>", lambda e: ham_thay_doi())

    cap_nhat_ds_lop(bo_loc)

    def khi_doi_nam_hoc(e):
        cap_nhat_ds_lop(bo_loc)
        ham_thay_doi()

    o_nam_hoc.bind("<<ComboboxSelected>>", khi_doi_nam_hoc)
    o_lop.bind("<<ComboboxSelected>>", lambda e: ham_thay_doi())
    return bo_loc


def lay_gia_tri_bo_loc(bo_loc):
    lop_id = giao_dien.lay_id_combo(bo_loc["lop"])
    nam_hoc_id = giao_dien.lay_id_combo(bo_loc["nam_hoc"])
    hoc_ky_id = None
    if bo_loc["hoc_ky"] is not None:
        hoc_ky_id = giao_dien.lay_id_combo(bo_loc["hoc_ky"])
    return lop_id, hoc_ky_id, nam_hoc_id


# -------- Giao diện trang --------
def hien_thi(khung):
    giao_dien.tao_tieu_de(khung, "Quản lý lớp học")

    hang_loc = giao_dien.tao_khung_ngang(khung)
    giao_dien.tao_nhan(hang_loc, "Năm học:", True).pack(side="left", padx=(0, 5))
    tt["o_nam_hoc"] = giao_dien.tao_combo(hang_loc, database.lay_ds_nam_hoc(), 11)
    tt["o_nam_hoc"].pack(side="left", padx=(0, 15))
    giao_dien.chon_id_combo(tt["o_nam_hoc"], database.lay_id_nam_hoc_hien_tai())
    tt["o_nam_hoc"].bind("<<ComboboxSelected>>", lambda e: tai_bang())

    hang_nut = giao_dien.tao_khung_ngang(khung)
    tt["o_tim"] = giao_dien.tao_o_tim_kiem(hang_nut, tai_bang)
    giao_dien.tao_nut(hang_nut, "Thêm lớp", bam_them, giao_dien.MAU_XANH_LA).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Sửa", bam_sua).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Xóa", bam_xoa, giao_dien.MAU_DO).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Thêm năm học", bam_them_nam_hoc, giao_dien.MAU_CAM).pack(side="left", padx=3)

    cac_cot = [
        ("ma_lop", "Mã lớp", 100, "center"),
        ("ten_lop", "Tên lớp", 180, "w"),
        ("khoi", "Khối", 70, "center"),
        ("nam_hoc", "Năm học", 110, "center"),
        ("si_so", "Sĩ số", 80, "center"),
        ("ghi_chu", "Ghi chú", 240, "w"),
    ]
    tt["bang"] = giao_dien.tao_bang(khung, cac_cot)
    tt["bang"].bind("<Double-1>", lambda e: bam_sua())
    tai_bang()


def tai_bang():
    bang = tt["bang"]
    giao_dien.xoa_bang(bang)
    nam_hoc_id = giao_dien.lay_id_combo(tt["o_nam_hoc"])
    tu_khoa = tt["o_tim"].get()
    for dong in lay_ds_lop(tu_khoa, nam_hoc_id):
        bang.insert("", "end", iid=str(dong[0]), values=(
            dong[1], dong[2], dong[3], dong[4], dong[6], dong[5]))


def cac_truong_lop():
    return [
        ("ma_lop", "Mã lớp:", "text", None),
        ("ten_lop", "Tên lớp:", "text", None),
        ("khoi", "Khối (6-12):", "text", None),
        ("ghi_chu", "Ghi chú:", "text", None),
    ]


def luu_lop_moi(gia_tri):
    nam_hoc_id = giao_dien.lay_id_combo(tt["o_nam_hoc"])
    return them_lop(gia_tri["ma_lop"], gia_tri["ten_lop"], gia_tri["khoi"],
                    nam_hoc_id, gia_tri["ghi_chu"])


def luu_lop_sua(gia_tri):
    nam_hoc_id = giao_dien.lay_id_combo(tt["o_nam_hoc"])
    return sua_lop(tt["lop_dang_sua"], gia_tri["ma_lop"], gia_tri["ten_lop"],
                   gia_tri["khoi"], nam_hoc_id, gia_tri["ghi_chu"])


def bam_them():
    da_luu = giao_dien.hop_thoai_nhap("Thêm lớp", cac_truong_lop(), {}, luu_lop_moi)
    if da_luu:
        tai_bang()


def bam_sua():
    dong_chon = giao_dien.lay_dong_chon(tt["bang"])
    if dong_chon is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một lớp trong bảng trước.")
        return
    lop = lay_lop_theo_id(int(dong_chon))
    if lop is None:
        tai_bang()
        return
    tt["lop_dang_sua"] = lop[0]
    gia_tri_dau = {"ma_lop": lop[1], "ten_lop": lop[2],
                   "khoi": str(lop[3]), "ghi_chu": lop[5]}
    da_luu = giao_dien.hop_thoai_nhap("Sửa lớp", cac_truong_lop(),
                                      gia_tri_dau, luu_lop_sua)
    if da_luu:
        tai_bang()


def bam_xoa():
    dong_chon = giao_dien.lay_dong_chon(tt["bang"])
    if dong_chon is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một lớp trong bảng trước.")
        return
    lop = lay_lop_theo_id(int(dong_chon))
    if lop is None:
        tai_bang()
        return
    cau_hoi = ("Xóa lớp " + lop[2] + "?\n\n"
               "Toàn bộ học sinh, điểm của lớp này cũng sẽ bị xóa.")
    if not giao_dien.hoi_xac_nhan(cau_hoi):
        return
    thanh_cong, thong_bao = xoa_lop(lop[0])
    if thanh_cong:
        giao_dien.thong_bao_thanh_cong(thong_bao)
        tai_bang()
    else:
        giao_dien.thong_bao_loi(thong_bao)


def bam_them_nam_hoc():
    def luu(gia_tri):
        return database.them_nam_hoc(gia_tri["ten"])

    ds_truong = [("ten", "Năm học (vd 2026-2027):", "text", None)]
    if giao_dien.hop_thoai_nhap("Thêm năm học", ds_truong, {}, luu):
        giao_dien.dat_ds_combo(tt["o_nam_hoc"], database.lay_ds_nam_hoc())
        giao_dien.chon_id_combo(tt["o_nam_hoc"], database.lay_id_nam_hoc_hien_tai())
        tai_bang()