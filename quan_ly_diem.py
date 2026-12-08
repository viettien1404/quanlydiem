# -*- coding: utf-8 -*-
"""
FILE: quan_ly_diem.py
CHỨC NĂNG: Quản lý điểm (TX, GK, CK), tính ĐTBmhk, xếp loại.
Hỗ trợ nhập trực tiếp trên bảng (như Excel) và nhập từ file Excel.
"""

import tkinter as tk
from tkinter import filedialog
import openpyxl

import database
import giao_dien
import quan_ly_lop
import tinh_diem

tt = {}

# Cột bảng điểm
CAC_COT = [
    ("ma_hs", "Mã HS", 85, "center"),
    ("ho_ten", "Họ và tên", 190, "w"),
    ("tx1", "TX1", 55, "center"),
    ("tx2", "TX2", 55, "center"),
    ("tx3", "TX3", 55, "center"),
    ("tx4", "TX4", 55, "center"),
    ("gk", "Giữa kỳ", 70, "center"),
    ("ck", "Cuối kỳ", 70, "center"),
    ("dtb", "ĐTBmhk", 75, "center"),
    ("xep_loai", "Xếp loại", 110, "center"),
]

# Vị trí cột -> (mã loại điểm, lần)
COT_DIEM = {
    2: ("TX", 1), 3: ("TX", 2), 4: ("TX", 3), 5: ("TX", 4),
    6: ("GK", 1), 7: ("CK", 1),
}


# =====================================================================
# PHẦN 1: XỬ LÝ DỮ LIỆU
# =====================================================================
def kiem_tra_diem(chu):
    chu = chu.strip().replace(",", ".")
    if chu == "":
        return True, None
    try:
        diem = float(chu)
    except ValueError:
        return False, "Điểm phải là số (ví dụ 7.5)"
    if not (0 <= diem <= 10):
        return False, "Điểm phải trong khoảng 0-10"
    return True, round(diem, 2)


def lay_id_loai_diem(ma_loai):
    ket_qua = database.lay_du_lieu("SELECT id FROM LOAI_DIEM WHERE ma = ?", (ma_loai,))
    return ket_qua[0][0]


def luu_diem(hoc_sinh_id, hoc_ky_id, nam_hoc_id, ma_loai, lan, chu_diem):
    hop_le, diem = kiem_tra_diem(chu_diem)
    if not hop_le:
        return False, diem

    loai_diem_id = lay_id_loai_diem(ma_loai)
    dieu_kien = (hoc_sinh_id, hoc_ky_id, nam_hoc_id, loai_diem_id, lan)
    da_co = database.lay_du_lieu(
        """SELECT id FROM BANG_DIEM
           WHERE hoc_sinh_id = ? AND hoc_ky_id = ? AND nam_hoc_id = ?
                 AND loai_diem_id = ? AND lan = ?""", dieu_kien)

    if diem is None:
        if len(da_co) > 0:
            database.chay_lenh("DELETE FROM BANG_DIEM WHERE id = ?", (da_co[0][0],))
        return True, "Đã xóa điểm"

    if len(da_co) > 0:
        database.chay_lenh("UPDATE BANG_DIEM SET diem = ? WHERE id = ?", (diem, da_co[0][0]))
    else:
        database.chay_lenh(
            """INSERT INTO BANG_DIEM (hoc_sinh_id, hoc_ky_id, nam_hoc_id, loai_diem_id, lan, diem)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (hoc_sinh_id, hoc_ky_id, nam_hoc_id, loai_diem_id, lan, diem))
    return True, "Đã lưu điểm"


def xoa_diem_hoc_sinh(hoc_sinh_id, hoc_ky_id, nam_hoc_id):
    database.chay_lenh(
        "DELETE FROM BANG_DIEM WHERE hoc_sinh_id = ? AND hoc_ky_id = ? AND nam_hoc_id = ?",
        (hoc_sinh_id, hoc_ky_id, nam_hoc_id))
    return True, "Đã xóa toàn bộ điểm"


def tao_dong_diem(hoc_sinh_id, ma_hs, ho_ten, ds_diem, he_so):
    dong = {
        "id": hoc_sinh_id, "ma_hs": ma_hs, "ho_ten": ho_ten,
        "tx": [None, None, None, None], "gk": None, "ck": None,
    }
    for ma_loai, lan, diem in ds_diem:
        if ma_loai == "TX":
            dong["tx"][lan - 1] = diem
        elif ma_loai == "GK":
            dong["gk"] = diem
        elif ma_loai == "CK":
            dong["ck"] = diem

    ds_tx_da_nhap = [d for d in dong["tx"] if d is not None]
    dong["dtb"] = tinh_diem.tinh_dtb(ds_tx_da_nhap, dong["gk"], dong["ck"], he_so)
    dong["xep_loai"] = tinh_diem.xep_loai(dong["dtb"])
    return dong


def lay_bang_diem_lop(lop_id, hoc_ky_id, nam_hoc_id):
    he_so = tinh_diem.lay_he_so()
    ds_hoc_sinh = database.lay_du_lieu(
        "SELECT id, ma_hs, ho_ten FROM HOC_SINH WHERE lop_id = ?", (lop_id,))

    ds_diem_ca_lop = database.lay_du_lieu(
        """SELECT bd.hoc_sinh_id, ld.ma, bd.lan, bd.diem
           FROM BANG_DIEM bd
           JOIN LOAI_DIEM ld ON ld.id = bd.loai_diem_id
           JOIN HOC_SINH hs ON hs.id = bd.hoc_sinh_id
           WHERE hs.lop_id = ? AND bd.hoc_ky_id = ? AND bd.nam_hoc_id = ?""",
        (lop_id, hoc_ky_id, nam_hoc_id))

    diem_theo_hs = {}
    for hoc_sinh_id, ma_loai, lan, diem in ds_diem_ca_lop:
        if hoc_sinh_id not in diem_theo_hs:
            diem_theo_hs[hoc_sinh_id] = []
        diem_theo_hs[hoc_sinh_id].append((ma_loai, lan, diem))

    ket_qua = []
    for hoc_sinh_id, ma_hs, ho_ten in ds_hoc_sinh:
        ds_diem = diem_theo_hs.get(hoc_sinh_id, [])
        ket_qua.append(tao_dong_diem(hoc_sinh_id, ma_hs, ho_ten, ds_diem, he_so))

    ket_qua.sort(key=lambda dong: database.khoa_sap_xep_ten(dong["ho_ten"]))
    return ket_qua


def lay_dtb_hoc_sinh(hoc_sinh_id, hoc_ky_id, nam_hoc_id):
    he_so = tinh_diem.lay_he_so()
    ds_diem = database.lay_du_lieu(
        """SELECT ld.ma, bd.lan, bd.diem
           FROM BANG_DIEM bd JOIN LOAI_DIEM ld ON ld.id = bd.loai_diem_id
           WHERE bd.hoc_sinh_id = ? AND bd.hoc_ky_id = ? AND bd.nam_hoc_id = ?""",
        (hoc_sinh_id, hoc_ky_id, nam_hoc_id))
    dong = tao_dong_diem(hoc_sinh_id, "", "", ds_diem, he_so)
    return dong["dtb"]


def chuyen_dong_diem_thanh_chu(dong):
    cd = tinh_diem.dinh_dang_diem
    return (dong["ma_hs"], dong["ho_ten"],
            cd(dong["tx"][0]), cd(dong["tx"][1]), cd(dong["tx"][2]), cd(dong["tx"][3]),
            cd(dong["gk"]), cd(dong["ck"]),
            tinh_diem.dinh_dang_dtb(dong["dtb"]), dong["xep_loai"])


# =====================================================================
# PHẦN 2: GIAO DIỆN
# =====================================================================
def hien_thi(khung):
    giao_dien.tao_tieu_de(khung, "Quản lý điểm (Thông tư 22/2021)")
    tt["o_nhap"] = None
    tt["ds_dong"] = {}

    hang_loc = giao_dien.tao_khung_ngang(khung)
    tt["bo_loc"] = quan_ly_lop.tao_bo_loc_lop(hang_loc, tai_bang)

    hang_nut = giao_dien.tao_khung_ngang(khung)
    tt["o_tim"] = giao_dien.tao_o_tim_kiem(hang_nut, tai_bang)
    giao_dien.tao_nut(hang_nut, "Nhập điểm HS", bam_nhap_diem_hs, giao_dien.MAU_XANH_LA).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Xóa điểm HS", bam_xoa_diem_hs, giao_dien.MAU_DO).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Nhập từ Excel", bam_nhap_excel_diem, giao_dien.MAU_CAM).pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Tải file mẫu", bam_tai_file_mau, "#78909C").pack(side="left", padx=3)
    giao_dien.tao_nut(hang_nut, "Cách tính điểm", bam_cach_tinh, giao_dien.MAU_CAM).pack(side="left", padx=3)

    tt["bang"] = giao_dien.tao_bang(khung, CAC_COT)
    tt["bang"].tag_configure("tot", foreground=giao_dien.MAU_XANH_LA)
    tt["bang"].tag_configure("cci", foreground=giao_dien.MAU_DO)
    tt["bang"].bind("<Double-1>", khi_bam_doi)

    giao_dien.tao_nhan(
        khung,
        "Mẹo: bấm đúp ô điểm để nhập nhanh, Enter lưu & xuống dòng. "
        "Để trống = xóa điểm. Bấm đúp vào tên HS để nhập cả dòng."
    ).pack(anchor="w")
    tai_bang()


def lay_lua_chon():
    return quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])


def tai_bang():
    huy_o_nhap()
    bang = tt["bang"]
    giao_dien.xoa_bang(bang)
    tt["ds_dong"] = {}

    lop_id, hoc_ky_id, nam_hoc_id = lay_lua_chon()
    if lop_id is None or hoc_ky_id is None or nam_hoc_id is None:
        return

    tu_khoa = tt["o_tim"].get()
    for dong in lay_bang_diem_lop(lop_id, hoc_ky_id, nam_hoc_id):
        tt["ds_dong"][str(dong["id"])] = dong
        if not database.khop_tu_khoa(tu_khoa, [dong["ma_hs"], dong["ho_ten"]]):
            continue
        nhan = ()
        if dong["dtb"] is not None:
            if dong["dtb"] >= tinh_diem.DIEM_TOT:
                nhan = ("tot",)
            elif dong["dtb"] < tinh_diem.DIEM_DAT:
                nhan = ("cci",)
        bang.insert("", "end", iid=str(dong["id"]),
                    values=chuyen_dong_diem_thanh_chu(dong), tags=nhan)


# ---------------- Nhập điểm trực tiếp trên bảng ----------------
def huy_o_nhap():
    o_nhap = tt.get("o_nhap")
    if o_nhap is not None:
        o_nhap.unbind("<FocusOut>")
        o_nhap.destroy()
    tt["o_nhap"] = None


def khi_bam_doi(su_kien):
    bang = tt["bang"]
    dong_id = bang.identify_row(su_kien.y)
    ten_cot = bang.identify_column(su_kien.x)
    if dong_id == "" or ten_cot == "":
        return
    vi_tri_cot = int(ten_cot[1:]) - 1
    if vi_tri_cot in COT_DIEM:
        bat_dau_nhap_o(dong_id, vi_tri_cot)
    elif vi_tri_cot in [0, 1]:
        bang.selection_set(dong_id)
        bam_nhap_diem_hs()


def bat_dau_nhap_o(dong_id, vi_tri_cot):
    huy_o_nhap()
    bang = tt["bang"]
    bang.see(dong_id)
    bang.update_idletasks()
    toa_do = bang.bbox(dong_id, "#" + str(vi_tri_cot + 1))
    if not toa_do:
        return
    x, y, rong, cao = toa_do

    bang.selection_set(dong_id)
    o_nhap = tk.Entry(bang, justify="center", font=(giao_dien.FONT, 10),
                      relief="solid", bd=1)
    o_nhap.place(x=x, y=y, width=rong, height=cao)
    o_nhap.insert(0, bang.set(dong_id, CAC_COT[vi_tri_cot][0]))
    o_nhap.select_range(0, "end")
    o_nhap.focus_set()

    tt["o_nhap"] = o_nhap
    tt["o_nhap_dong"] = dong_id
    tt["o_nhap_cot"] = vi_tri_cot
    o_nhap.bind("<Return>", khi_nhan_enter)
    o_nhap.bind("<Escape>", lambda e: huy_o_nhap())
    o_nhap.bind("<FocusOut>", khi_mat_focus)


def luu_o_nhap():
    o_nhap = tt["o_nhap"]
    dong_id = tt["o_nhap_dong"]
    vi_tri_cot = tt["o_nhap_cot"]
    lop_id, hoc_ky_id, nam_hoc_id = lay_lua_chon()
    ma_loai, lan = COT_DIEM[vi_tri_cot]
    return luu_diem(int(dong_id), hoc_ky_id, nam_hoc_id, ma_loai, lan, o_nhap.get())


def khi_nhan_enter(su_kien):
    o_nhap = tt["o_nhap"]
    dong_id = tt["o_nhap_dong"]
    vi_tri_cot = tt["o_nhap_cot"]

    o_nhap.unbind("<FocusOut>")
    thanh_cong, thong_bao = luu_o_nhap()
    if not thanh_cong:
        giao_dien.thong_bao_loi(thong_bao)
        o_nhap.bind("<FocusOut>", khi_mat_focus)
        o_nhap.focus_set()
        return

    giao_dien.hien_trang_thai(thong_bao)
    tai_bang()
    ds_dong = list(tt["bang"].get_children())
    if dong_id in ds_dong:
        vi_tri = ds_dong.index(dong_id)
        if vi_tri + 1 < len(ds_dong):
            bat_dau_nhap_o(ds_dong[vi_tri + 1], vi_tri_cot)
        else:
            tt["bang"].selection_set(dong_id)


def khi_mat_focus(su_kien):
    if tt.get("o_nhap") is None:
        return
    thanh_cong, thong_bao = luu_o_nhap()
    dong_id = tt["o_nhap_dong"]
    if thanh_cong:
        giao_dien.hien_trang_thai(thong_bao)
        tai_bang()
        if tt["bang"].exists(dong_id):
            tt["bang"].selection_set(dong_id)
    else:
        giao_dien.hien_trang_thai("Chưa lưu: " + thong_bao)
        huy_o_nhap()


# ---------------- Nhập điểm cả dòng bằng hộp thoại ----------------
def cac_truong_diem():
    return [
        ("tx1", "Điểm thường xuyên 1:", "text", None),
        ("tx2", "Điểm thường xuyên 2:", "text", None),
        ("tx3", "Điểm thường xuyên 3:", "text", None),
        ("tx4", "Điểm thường xuyên 4:", "text", None),
        ("gk", "Điểm giữa kỳ:", "text", None),
        ("ck", "Điểm cuối kỳ:", "text", None),
    ]


def luu_diem_tu_hop_thoai(gia_tri):
    for khoa in gia_tri:
        hop_le, thong_bao = kiem_tra_diem(gia_tri[khoa])
        if not hop_le:
            return False, "Ô '" + khoa.upper() + "': " + thong_bao

    hoc_sinh_id = tt["hs_dang_nhap"]
    lop_id, hoc_ky_id, nam_hoc_id = lay_lua_chon()
    ds_luu = [
        ("tx1", "TX", 1), ("tx2", "TX", 2), ("tx3", "TX", 3), ("tx4", "TX", 4),
        ("gk", "GK", 1), ("ck", "CK", 1),
    ]
    for khoa, ma_loai, lan in ds_luu:
        luu_diem(hoc_sinh_id, hoc_ky_id, nam_hoc_id, ma_loai, lan, gia_tri[khoa])
    return True, "Đã lưu điểm của học sinh"


def bam_nhap_diem_hs():
    dong_chon = giao_dien.lay_dong_chon(tt["bang"])
    if dong_chon is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một học sinh trong bảng trước.")
        return
    dong = tt["ds_dong"][dong_chon]
    tt["hs_dang_nhap"] = dong["id"]
    cd = tinh_diem.dinh_dang_diem
    gia_tri_dau = {
        "tx1": cd(dong["tx"][0]), "tx2": cd(dong["tx"][1]),
        "tx3": cd(dong["tx"][2]), "tx4": cd(dong["tx"][3]),
        "gk": cd(dong["gk"]), "ck": cd(dong["ck"]),
    }
    tieu_de = "Nhập điểm: " + dong["ho_ten"]
    mo_ta = "Điểm 0-10, có thể dùng dấu phẩy hoặc dấu chấm. Để trống nếu chưa có."
    da_luu = giao_dien.hop_thoai_nhap(tieu_de, cac_truong_diem(), gia_tri_dau,
                                      luu_diem_tu_hop_thoai, mo_ta)
    if da_luu:
        tai_bang()
        if tt["bang"].exists(str(dong["id"])):
            tt["bang"].selection_set(str(dong["id"]))


def bam_xoa_diem_hs():
    dong_chon = giao_dien.lay_dong_chon(tt["bang"])
    if dong_chon is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một học sinh trong bảng trước.")
        return
    dong = tt["ds_dong"][dong_chon]
    lop_id, hoc_ky_id, nam_hoc_id = lay_lua_chon()
    if not giao_dien.hoi_xac_nhan("Xóa toàn bộ điểm của " + dong["ho_ten"] + " trong học kỳ này?"):
        return
    thanh_cong, thong_bao = xoa_diem_hoc_sinh(dong["id"], hoc_ky_id, nam_hoc_id)
    giao_dien.thong_bao_thanh_cong(thong_bao)
    tai_bang()


# ---------------- Nhập điểm từ Excel ----------------
def chuyen_o_diem(gia_tri):
    if gia_tri is None or str(gia_tri).strip() == "":
        return None
    try:
        diem = float(str(gia_tri).replace(",", "."))
    except ValueError:
        return None
    if 0 <= diem <= 10:
        return round(diem, 2)
    return None


def nhap_diem_tu_excel(duong_dan_file, lop_id, hoc_ky_id, nam_hoc_id):
    try:
        wb = openpyxl.load_workbook(duong_dan_file, data_only=True)
    except Exception as loi:
        return 0, ["Không mở được file: " + str(loi)]

    ds_ma_hs = {}
    for hs_id, ma_hs in database.lay_du_lieu(
            "SELECT id, ma_hs FROM HOC_SINH WHERE lop_id = ?", (lop_id,)):
        ds_ma_hs[ma_hs.strip().upper()] = hs_id

    so_nhap = 0
    ds_loi = []
    so_dong = 1
    for dong in wb.active.iter_rows(min_row=2, values_only=True):
        so_dong = so_dong + 1
        cac_o = list(dong) + [None] * 9
        ma_hs = str(cac_o[0] or "").strip().upper()
        if ma_hs == "":
            continue
        if ma_hs not in ds_ma_hs:
            ds_loi.append("Dòng %d: mã HS %s không có trong lớp" % (so_dong, ma_hs))
            continue

        hoc_sinh_id = ds_ma_hs[ma_hs]
        ds_cot = [
            ("TX", 1, cac_o[2]), ("TX", 2, cac_o[3]),
            ("TX", 3, cac_o[4]), ("TX", 4, cac_o[5]),
            ("GK", 1, cac_o[6]), ("CK", 1, cac_o[7]),
        ]
        for ma_loai, lan, o in ds_cot:
            diem = chuyen_o_diem(o)
            if diem is None and (o is None or str(o).strip() == ""):
                continue
            if diem is None:
                ds_loi.append("Dòng %d: điểm %s không hợp lệ" % (so_dong, str(o)))
                continue
            luu_diem(hoc_sinh_id, hoc_ky_id, nam_hoc_id, ma_loai, lan, str(diem))
        so_nhap = so_nhap + 1
    return so_nhap, ds_loi


def bam_nhap_excel_diem():
    lop_id, hoc_ky_id, nam_hoc_id = lay_lua_chon()
    if lop_id is None or hoc_ky_id is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn lớp và học kỳ cụ thể trước.")
        return
    duong_dan = filedialog.askopenfilename(
        title="Chọn file Excel điểm",
        filetypes=[("Excel", "*.xlsx *.xlsm"), ("Tất cả", "*.*")])
    if duong_dan == "":
        return
    so_nhap, ds_loi = nhap_diem_tu_excel(duong_dan, lop_id, hoc_ky_id, nam_hoc_id)
    if len(ds_loi) > 0:
        noi_dung = "Đã nhập %d HS.\nCó %d lỗi:\n%s" % (
            so_nhap, len(ds_loi), "\n".join(ds_loi[:10]))
        giao_dien.thong_bao_canh_bao(noi_dung)
    else:
        giao_dien.thong_bao_thanh_cong("Đã nhập điểm cho %d HS." % so_nhap)
    tai_bang()


def bam_tai_file_mau():
    lop_id, hoc_ky_id, nam_hoc_id = lay_lua_chon()
    if lop_id is None:
        giao_dien.thong_bao_canh_bao("Hãy chọn một lớp trước.")
        return
    duong_dan = filedialog.asksaveasfilename(
        title="Lưu file Excel điểm mẫu", defaultextension=".xlsx",
        initialdir=database.THU_MUC_EXPORTS, initialfile="mau_nhap_diem.xlsx",
        filetypes=[("Excel", "*.xlsx")])
    if duong_dan == "":
        return
    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Diem"
        ws.append(["Mã HS", "Họ tên", "TX1", "TX2", "TX3", "TX4", "GK", "CK"])
        ds = database.lay_du_lieu(
            "SELECT ma_hs, ho_ten FROM HOC_SINH WHERE lop_id = ? ORDER BY ho_ten", (lop_id,))
        for ma_hs, ho_ten in ds:
            ws.append([ma_hs, ho_ten, "", "", "", "", "", ""])
        for cot in "ABCDEFGH":
            ws.column_dimensions[cot].width = 12
        wb.save(duong_dan)
        giao_dien.thong_bao_thanh_cong("Đã tạo file mẫu: " + duong_dan)
    except Exception as loi:
        giao_dien.thong_bao_loi("Lỗi tạo file: " + str(loi))


# ---------------- Cách tính điểm ----------------
def cac_truong_cach_tinh():
    return [
        ("GK", "Hệ số điểm giữa kỳ:", "text", None),
        ("CK", "Hệ số điểm cuối kỳ:", "text", None),
    ]


def luu_cach_tinh(gia_tri):
    return tinh_diem.cap_nhat_he_so(gia_tri)


def bam_cach_tinh():
    he_so = tinh_diem.lay_he_so()
    gia_tri_dau = {
        "GK": "%g" % he_so.get("GK", 2),
        "CK": "%g" % he_so.get("CK", 3),
    }
    mo_ta = ("Công thức TT22/2021:\n"
             "ĐTBmhk = (Tổng ĐĐGtx + 2×ĐĐGgk + 3×ĐĐGck) / (Số ĐĐGtx + 5)\n"
             "ĐTBmcn = (ĐTBmhkI + 2×ĐTBmhkII) / 3\n"
             "Mặc định: GK=2, CK=3. Điểm chưa nhập không bị tính là 0.")
    if giao_dien.hop_thoai_nhap("Cách tính điểm", cac_truong_cach_tinh(),
                                 gia_tri_dau, luu_cach_tinh, mo_ta):
        tai_bang()