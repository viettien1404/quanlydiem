# -*- coding: utf-8 -*-
"""
FILE: tinh_diem.py
CHỨC NĂNG: Công thức điểm & xếp loại theo Thông tư 22/2021/TT-BGDĐT.

- ĐTBmhk = (TĐĐGtx + 2×ĐĐGgk + 3×ĐĐGck) / (Số ĐĐGtx + 5)
- ĐTBmcn = (ĐTBmhkI + 2×ĐTBmhkII) / 3
- Xếp loại: Tốt (≥8.0) / Khá (≥6.5) / Đạt (≥5.0) / Chưa đạt (<5.0)
"""

import database

DIEM_TOT = 8.0
DIEM_KHA = 6.5
DIEM_DAT = 5.0


def lay_he_so():
    ket_qua = {}
    for ma, he_so in database.lay_du_lieu("SELECT ma, he_so FROM LOAI_DIEM"):
        ket_qua[ma] = he_so
    return ket_qua


def cap_nhat_he_so(gia_tri):
    for ma_loai in ["GK", "CK"]:
        chu = gia_tri.get(ma_loai, "").strip().replace(",", ".")
        try:
            he_so = float(chu)
        except ValueError:
            return False, "Hệ số " + ma_loai + " phải là số"
        if he_so < 0:
            return False, "Hệ số " + ma_loai + " không được âm"
        database.chay_lenh("UPDATE LOAI_DIEM SET he_so = ? WHERE ma = ?", (he_so, ma_loai))
    return True, "Đã cập nhật cách tính điểm"


def tinh_dtb(ds_tx, gk, ck, he_so):
    """
    ĐTBmhk theo TT22. Phải có đủ GK và CK mới tính được.
    ds_tx: list điểm thường xuyên đã nhập.
    """
    if gk is None or ck is None:
        return None

    he_so_gk = he_so.get("GK", 2)
    he_so_ck = he_so.get("CK", 3)

    tong = 0.0
    so_luong = 0
    for diem in ds_tx:
        if diem is not None:
            tong = tong + diem
            so_luong = so_luong + 1

    tong = tong + he_so_gk * gk + he_so_ck * ck
    so_luong = so_luong + he_so_gk + he_so_ck

    if so_luong == 0:
        return None
    return round(tong / so_luong, 2)


def tinh_dtb_ca_nam(dtb_hk1, dtb_hk2):
    if dtb_hk1 is None or dtb_hk2 is None:
        return None
    return round((dtb_hk1 + 2 * dtb_hk2) / 3, 2)


def xep_loai(dtb):
    if dtb is None:
        return ""
    if dtb >= DIEM_TOT:
        return "Tốt"
    if dtb >= DIEM_KHA:
        return "Khá"
    if dtb >= DIEM_DAT:
        return "Đạt"
    return "Chưa đạt"


def dinh_dang_diem(diem):
    if diem is None:
        return ""
    if diem == int(diem):
        return str(int(diem))
    return "%.2f" % diem


def dinh_dang_dtb(dtb):
    if dtb is None:
        return ""
    return "%.2f" % dtb