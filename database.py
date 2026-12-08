# -*- coding: utf-8 -*-
"""
FILE: database.py
CHỨC NĂNG: Tạo và làm việc với SQLite. Chỉ gồm các bảng cần thiết
cho đề tài Quản lý điểm theo Thông tư 22 (đã bỏ bảng DANH_GIA).
"""

import os
import sqlite3
import datetime
import unicodedata

# -------- Đường dẫn --------
THU_MUC_GOC = os.path.dirname(os.path.abspath(__file__))
THU_MUC_DATA = os.path.join(THU_MUC_GOC, "data")
THU_MUC_EXPORTS = os.path.join(THU_MUC_GOC, "exports")
DUONG_DAN_DB = os.path.join(THU_MUC_DATA, "tinhoc_score.db")


def tao_thu_muc():
    for thu_muc in [THU_MUC_DATA, THU_MUC_EXPORTS]:
        if not os.path.exists(thu_muc):
            os.makedirs(thu_muc)


# -------- Kết nối --------
def ket_noi():
    ket_noi_db = sqlite3.connect(DUONG_DAN_DB)
    ket_noi_db.execute("PRAGMA foreign_keys = ON")
    return ket_noi_db


def lay_du_lieu(sql, tham_so=()):
    ket_noi_db = ket_noi()
    try:
        con_tro = ket_noi_db.cursor()
        con_tro.execute(sql, tham_so)
        return con_tro.fetchall()
    finally:
        ket_noi_db.close()


def chay_lenh(sql, tham_so=()):
    ket_noi_db = ket_noi()
    try:
        con_tro = ket_noi_db.cursor()
        con_tro.execute(sql, tham_so)
        ket_noi_db.commit()
        return con_tro.lastrowid
    finally:
        ket_noi_db.close()


# -------- Tạo bảng --------
def tao_bang():
    cau_lenh = """
    CREATE TABLE IF NOT EXISTS NAM_HOC (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ten TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS HOC_KY (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ten TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS LOAI_DIEM (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ma TEXT NOT NULL UNIQUE,
        ten TEXT NOT NULL,
        he_so REAL NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS LOP_HOC (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ma_lop TEXT NOT NULL,
        ten_lop TEXT NOT NULL,
        khoi INTEGER NOT NULL CHECK (khoi BETWEEN 6 AND 12),
        nam_hoc_id INTEGER NOT NULL,
        ghi_chu TEXT DEFAULT '',
        UNIQUE (ma_lop, nam_hoc_id),
        FOREIGN KEY (nam_hoc_id) REFERENCES NAM_HOC (id)
    );

    CREATE TABLE IF NOT EXISTS HOC_SINH (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ma_hs TEXT NOT NULL UNIQUE,
        ho_ten TEXT NOT NULL,
        ngay_sinh TEXT DEFAULT '',
        gioi_tinh TEXT DEFAULT 'Nam',
        lop_id INTEGER NOT NULL,
        ghi_chu TEXT DEFAULT '',
        FOREIGN KEY (lop_id) REFERENCES LOP_HOC (id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS BANG_DIEM (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hoc_sinh_id INTEGER NOT NULL,
        hoc_ky_id INTEGER NOT NULL,
        nam_hoc_id INTEGER NOT NULL,
        loai_diem_id INTEGER NOT NULL,
        lan INTEGER NOT NULL DEFAULT 1,
        diem REAL NOT NULL CHECK (diem >= 0 AND diem <= 10),
        UNIQUE (hoc_sinh_id, hoc_ky_id, nam_hoc_id, loai_diem_id, lan),
        FOREIGN KEY (hoc_sinh_id) REFERENCES HOC_SINH (id) ON DELETE CASCADE,
        FOREIGN KEY (hoc_ky_id) REFERENCES HOC_KY (id),
        FOREIGN KEY (nam_hoc_id) REFERENCES NAM_HOC (id),
        FOREIGN KEY (loai_diem_id) REFERENCES LOAI_DIEM (id)
    );
    """
    ket_noi_db = ket_noi()
    try:
        ket_noi_db.executescript(cau_lenh)
        # Nếu DB cũ còn bảng DANH_GIA thì dọn
        ket_noi_db.execute("DROP TABLE IF EXISTS DANH_GIA")
        ket_noi_db.commit()
    finally:
        ket_noi_db.close()


def nam_hoc_hien_tai():
    """Ví dụ '2026-2027'. Năm học bắt đầu từ tháng 8."""
    hom_nay = datetime.date.today()
    if hom_nay.month >= 8:
        nam_bat_dau = hom_nay.year
    else:
        nam_bat_dau = hom_nay.year - 1
    return str(nam_bat_dau) + "-" + str(nam_bat_dau + 1)


def them_du_lieu_mac_dinh():
    chay_lenh("INSERT OR IGNORE INTO HOC_KY (ten) VALUES (?)", ("Học kỳ 1",))
    chay_lenh("INSERT OR IGNORE INTO HOC_KY (ten) VALUES (?)", ("Học kỳ 2",))

    # TX: hệ số 1 (mỗi điểm), GK: 2, CK: 3 (theo TT22)
    ds_loai_diem = [
        ("TX", "Điểm thường xuyên", 1),
        ("GK", "Điểm giữa kỳ", 2),
        ("CK", "Điểm cuối kỳ", 3),
    ]
    for loai in ds_loai_diem:
        chay_lenh("INSERT OR IGNORE INTO LOAI_DIEM (ma, ten, he_so) VALUES (?, ?, ?)", loai)

    nam_hien_tai = int(nam_hoc_hien_tai().split("-")[0])
    for nam in range(nam_hien_tai - 2, nam_hien_tai + 2):
        ten_nam = str(nam) + "-" + str(nam + 1)
        chay_lenh("INSERT OR IGNORE INTO NAM_HOC (ten) VALUES (?)", (ten_nam,))


def khoi_tao_database():
    tao_thu_muc()
    tao_bang()
    them_du_lieu_mac_dinh()


# -------- Hàm dùng chung --------
def lay_ds_nam_hoc():
    return lay_du_lieu("SELECT id, ten FROM NAM_HOC ORDER BY ten DESC")


def lay_ds_hoc_ky():
    return lay_du_lieu("SELECT id, ten FROM HOC_KY ORDER BY id")


def lay_id_nam_hoc_theo_ten(ten):
    ket_qua = lay_du_lieu("SELECT id FROM NAM_HOC WHERE ten = ?", (ten,))
    if len(ket_qua) == 0:
        return None
    return ket_qua[0][0]


def lay_id_nam_hoc_hien_tai():
    return lay_id_nam_hoc_theo_ten(nam_hoc_hien_tai())


def lay_ten_theo_id(ten_bang, ten_cot, ma_id):
    sql = "SELECT " + ten_cot + " FROM " + ten_bang + " WHERE id = ?"
    ket_qua = lay_du_lieu(sql, (ma_id,))
    if len(ket_qua) == 0:
        return ""
    return ket_qua[0][0]


def them_nam_hoc(ten):
    ten = ten.strip()
    phan = ten.split("-")
    if len(phan) != 2 or not phan[0].isdigit() or not phan[1].isdigit():
        return False, "Năm học phải có dạng 2027-2028"
    if int(phan[1]) != int(phan[0]) + 1:
        return False, "Hai năm phải liên tiếp, ví dụ 2027-2028"
    if lay_id_nam_hoc_theo_ten(ten) is not None:
        return False, "Năm học " + ten + " đã có"
    chay_lenh("INSERT INTO NAM_HOC (ten) VALUES (?)", (ten,))
    return True, "Đã thêm năm học " + ten


def bo_dau(chu):
    """'Nguyễn Đức' -> 'Nguyen Duc' (để tìm kiếm, sắp xếp)."""
    chu = unicodedata.normalize("NFD", str(chu))
    ket_qua = ""
    for ky_tu in chu:
        if unicodedata.category(ky_tu) != "Mn":
            ket_qua = ket_qua + ky_tu
    return ket_qua.replace("đ", "d").replace("Đ", "D")


def khop_tu_khoa(tu_khoa, ds_chuoi):
    tu = bo_dau(tu_khoa.strip().lower())
    if tu == "":
        return True
    for chuoi in ds_chuoi:
        if chuoi is None:
            continue
        if tu in bo_dau(str(chuoi).lower()):
            return True
    return False


def khoa_sap_xep_ten(ho_ten):
    cac_tu = ho_ten.split()
    if len(cac_tu) == 0:
        return ("", "")
    return (bo_dau(cac_tu[-1].lower()), bo_dau(ho_ten.lower()))