# -*- coding: utf-8 -*-
"""
FILE: thong_ke.py
CHỨC NĂNG: Thống kê - Xếp loại học tập theo TT22:
- Phổ điểm
- Tỷ lệ xếp loại
- So sánh ĐTB các lớp
- Danh sách HS giảm điểm giữa HK1 & HK2
"""

import tkinter as tk
from tkinter import ttk

import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import database
import giao_dien
import quan_ly_lop
import quan_ly_diem
import tinh_diem

tt = {}


# -------- Tính toán --------
def lay_bang_diem_dataframe(lop_id, hoc_ky_id, nam_hoc_id):
    ds_dong = quan_ly_diem.lay_bang_diem_lop(lop_id, hoc_ky_id, nam_hoc_id)
    du_lieu = []
    for dong in ds_dong:
        du_lieu.append({
            "ma_hs": dong["ma_hs"],
            "ho_ten": dong["ho_ten"],
            "dtb": dong["dtb"],
            "xep_loai": dong["xep_loai"],
        })
    return pd.DataFrame(du_lieu)


def thong_ke_xep_loai(df):
    if len(df) == 0:
        return {}
    df_co_diem = df[df["dtb"].notna()]
    dem = df_co_diem["xep_loai"].value_counts().to_dict()
    ket_qua = {}
    for loai in ["Tốt", "Khá", "Đạt", "Chưa đạt"]:
        ket_qua[loai] = dem.get(loai, 0)
    return ket_qua


def pho_diem(df):
    df_co_diem = df[df["dtb"].notna()]
    nhan = ["0-2", "2-4", "4-6", "6-8", "8-10"]
    dem = [0, 0, 0, 0, 0]
    for dtb in df_co_diem["dtb"]:
        if dtb < 2:
            dem[0] = dem[0] + 1
        elif dtb < 4:
            dem[1] = dem[1] + 1
        elif dtb < 6:
            dem[2] = dem[2] + 1
        elif dtb < 8:
            dem[3] = dem[3] + 1
        else:
            dem[4] = dem[4] + 1
    return nhan, dem


def so_sanh_cac_lop(nam_hoc_id, hoc_ky_id):
    ds_lop = quan_ly_lop.lay_ds_lop_cho_combo(nam_hoc_id)
    ten_lop = []
    dtb_trung_binh = []
    for lop_id, ten in ds_lop:
        df = lay_bang_diem_dataframe(lop_id, hoc_ky_id, nam_hoc_id)
        df_co_diem = df[df["dtb"].notna()]
        if len(df_co_diem) > 0:
            ten_lop.append(ten)
            dtb_trung_binh.append(round(df_co_diem["dtb"].mean(), 2))
    return ten_lop, dtb_trung_binh


def hoc_sinh_giam_diem(lop_id, nam_hoc_id):
    ds_ky = database.lay_ds_hoc_ky()
    if len(ds_ky) < 2:
        return []
    hk1_id, hk2_id = ds_ky[0][0], ds_ky[1][0]

    ds_hs = database.lay_du_lieu(
        "SELECT id, ma_hs, ho_ten FROM HOC_SINH WHERE lop_id = ?", (lop_id,))
    ket_qua = []
    for hs_id, ma_hs, ho_ten in ds_hs:
        dtb1 = quan_ly_diem.lay_dtb_hoc_sinh(hs_id, hk1_id, nam_hoc_id)
        dtb2 = quan_ly_diem.lay_dtb_hoc_sinh(hs_id, hk2_id, nam_hoc_id)
        if dtb1 is not None and dtb2 is not None:
            if dtb1 - dtb2 >= 0.5:
                ket_qua.append((ma_hs, ho_ten, dtb1, dtb2, round(dtb1 - dtb2, 2)))
    ket_qua.sort(key=lambda x: -x[4])
    return ket_qua


# -------- Giao diện --------
def hien_thi_trang_chu(khung):
    giao_dien.tao_tieu_de(khung, "Trang chủ")
    tk.Label(khung, text="TINHOC SCORE",
             bg=giao_dien.MAU_NEN, fg=giao_dien.MAU_XANH_DAM,
             font=(giao_dien.FONT, 24, "bold")).pack(anchor="w", pady=(20, 5))
    tk.Label(khung, text="Phần mềm Quản lý điểm và xếp loại học tập môn Tin học",
             bg=giao_dien.MAU_NEN, fg="#37474F",
             font=(giao_dien.FONT, 12)).pack(anchor="w")
    tk.Label(khung, text="Theo Thông tư 22/2021/TT-BGDĐT",
             bg=giao_dien.MAU_NEN, fg=giao_dien.MAU_XANH,
             font=(giao_dien.FONT, 11, "italic")).pack(anchor="w", pady=(0, 20))

    khung_thong_tin = tk.Frame(khung, bg="white",
                               highlightbackground="#D0DCEB", highlightthickness=1)
    khung_thong_tin.pack(fill="x", pady=10)
    tk.Label(khung_thong_tin,
             text="Công thức trọng tâm:",
             bg="white", fg=giao_dien.MAU_XANH_DAM,
             font=(giao_dien.FONT, 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
    tk.Label(khung_thong_tin,
             text="• ĐTBmhk = (Tổng ĐĐGtx + 2×ĐĐGgk + 3×ĐĐGck) / (Số ĐĐGtx + 5)",
             bg="white", fg=giao_dien.MAU_CHU,
             font=(giao_dien.FONT, 11)).pack(anchor="w", padx=25)
    tk.Label(khung_thong_tin,
             text="• ĐTBmcn = (ĐTBmhkI + 2×ĐTBmhkII) / 3",
             bg="white", fg=giao_dien.MAU_CHU,
             font=(giao_dien.FONT, 11)).pack(anchor="w", padx=25)
    tk.Label(khung_thong_tin,
             text="• Xếp loại: Tốt (≥8.0) | Khá (≥6.5) | Đạt (≥5.0) | Chưa đạt (<5.0)",
             bg="white", fg=giao_dien.MAU_CHU,
             font=(giao_dien.FONT, 11)).pack(anchor="w", padx=25, pady=(0, 10))

    tk.Label(khung,
             text="Chọn một mục ở menu bên trái để bắt đầu.",
             bg=giao_dien.MAU_NEN, fg="#546E7A",
             font=(giao_dien.FONT, 11)).pack(anchor="w", pady=15)


def hien_thi_thong_ke(khung):
    giao_dien.tao_tieu_de(khung, "Thống kê - Xếp loại học tập")

    hang_loc = giao_dien.tao_khung_ngang(khung)
    tt["bo_loc"] = quan_ly_lop.tao_bo_loc_lop(hang_loc, tai_thong_ke)

    so_tab = ttk.Notebook(khung)
    so_tab.pack(fill="both", expand=True, pady=10)

    khung_pho_diem = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_pho_diem, text="Phổ điểm")
    tt["khung_pho_diem"] = khung_pho_diem

    khung_xep_loai = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_xep_loai, text="Tỷ lệ xếp loại")
    tt["khung_xep_loai"] = khung_xep_loai

    khung_so_sanh = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_so_sanh, text="So sánh lớp")
    tt["khung_so_sanh"] = khung_so_sanh

    khung_giam_diem = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_giam_diem, text="HS giảm điểm")
    tt["khung_giam_diem"] = khung_giam_diem

    khung_bang = tk.Frame(khung_giam_diem, bg="white")
    khung_bang.pack(fill="both", expand=True, padx=10, pady=10)
    tt["bang_giam_diem"] = giao_dien.tao_bang(khung_bang, [
        ("ma_hs", "Mã HS", 90, "center"),
        ("ho_ten", "Họ tên", 200, "w"),
        ("hk1", "ĐTB HK1", 90, "center"),
        ("hk2", "ĐTB HK2", 90, "center"),
        ("giam", "Giảm", 80, "center"),
    ])

    tai_thong_ke()


def ve_bieu_do(khung, figure):
    for con in khung.winfo_children():
        con.destroy()
    canvas = FigureCanvasTkAgg(figure, master=khung)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


def tai_thong_ke():
    lop_id, hoc_ky_id, nam_hoc_id = quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])
    if lop_id is None or hoc_ky_id is None:
        return

    df = lay_bang_diem_dataframe(lop_id, hoc_ky_id, nam_hoc_id)

    # Tab phổ điểm
    nhan, dem = pho_diem(df)
    fig1 = Figure(figsize=(6, 4), dpi=100)
    ax1 = fig1.add_subplot(111)
    ax1.bar(nhan, dem, color="#1565C0")
    ax1.set_title("Phổ điểm ĐTBmhk")
    ax1.set_xlabel("Khoảng điểm")
    ax1.set_ylabel("Số học sinh")
    ve_bieu_do(tt["khung_pho_diem"], fig1)

    # Tab xếp loại
    dem_loai = thong_ke_xep_loai(df)
    fig2 = Figure(figsize=(6, 4), dpi=100)
    ax2 = fig2.add_subplot(111)
    ds_loai = list(dem_loai.keys())
    ds_so = list(dem_loai.values())
    mau = ["#2E7D32", "#1565C0", "#EF6C00", "#C62828"]
    ax2.bar(ds_loai, ds_so, color=mau)
    ax2.set_title("Tỷ lệ xếp loại")
    ax2.set_ylabel("Số học sinh")
    ve_bieu_do(tt["khung_xep_loai"], fig2)

    # Tab so sánh lớp
    ten_lop, dtb_lop = so_sanh_cac_lop(nam_hoc_id, hoc_ky_id)
    fig3 = Figure(figsize=(7, 4), dpi=100)
    ax3 = fig3.add_subplot(111)
    ax3.bar(ten_lop, dtb_lop, color="#1565C0")
    ax3.set_title("ĐTB trung bình các lớp")
    ax3.set_ylabel("ĐTB")
    for i, v in enumerate(dtb_lop):
        ax3.text(i, v + 0.1, str(v), ha="center")
    ve_bieu_do(tt["khung_so_sanh"], fig3)

    # Tab HS giảm điểm
    giao_dien.xoa_bang(tt["bang_giam_diem"])
    for dong in hoc_sinh_giam_diem(lop_id, nam_hoc_id):
        tt["bang_giam_diem"].insert("", "end", values=(
            dong[0], dong[1],
            tinh_diem.dinh_dang_dtb(dong[2]),
            tinh_diem.dinh_dang_dtb(dong[3]),
            "-%.2f" % dong[4]))