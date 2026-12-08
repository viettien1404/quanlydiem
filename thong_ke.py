# -*- coding: utf-8 -*-
"""
FILE: thong_ke.py
CHỨC NĂNG: Thống kê - Xếp loại học tập theo TT22.
Giao diện trực quan, có số liệu cụ thể trên biểu đồ, theo dõi tiến bộ HS.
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

# Màu sắc chuẩn cho xếp loại
MAU_XEP_LOAI = {
    "Tốt": "#2E7D32",      # Xanh lá
    "Khá": "#1565C0",      # Xanh dương
    "Đạt": "#EF6C00",      # Cam
    "Chưa đạt": "#C62828"  # Đỏ
}

# =====================================================================
# PHẦN 1: TÍNH TOÁN SỐ LIỆU
# =====================================================================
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


def lay_ds_tien_bo(lop_id, nam_hoc_id):
    """Trả về 3 danh sách: Tiến bộ, Giảm điểm, Chưa đạt cần hỗ trợ."""
    ds_ky = database.lay_ds_hoc_ky()
    if len(ds_ky) < 2:
        return [], [], []
    hk1_id, hk2_id = ds_ky[0][0], ds_ky[1][0]

    ds_hs = database.lay_du_lieu(
        "SELECT id, ma_hs, ho_ten FROM HOC_SINH WHERE lop_id = ?", (lop_id,))
    
    ds_tien_bo = []
    ds_giam_diem = []
    ds_chua_dat = []

    for hs_id, ma_hs, ho_ten in ds_hs:
        dtb1 = quan_ly_diem.lay_dtb_hoc_sinh(hs_id, hk1_id, nam_hoc_id)
        dtb2 = quan_ly_diem.lay_dtb_hoc_sinh(hs_id, hk2_id, nam_hoc_id)
        
        if dtb2 is not None and dtb2 < tinh_diem.DIEM_DAT:
            ds_chua_dat.append((ma_hs, ho_ten, dtb2))
            
        if dtb1 is not None and dtb2 is not None:
            chenh_lech = dtb2 - dtb1
            if chenh_lech >= 0.5:
                ds_tien_bo.append((ma_hs, ho_ten, dtb1, dtb2, chenh_lech))
            elif chenh_lech <= -0.5:
                ds_giam_diem.append((ma_hs, ho_ten, dtb1, dtb2, chenh_lech))

    ds_tien_bo.sort(key=lambda x: -x[4])
    ds_giam_diem.sort(key=lambda x: x[4])
    
    return ds_tien_bo, ds_giam_diem, ds_chua_dat


# =====================================================================
# PHẦN 2: GIAO DIỆN
# =====================================================================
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

    # Tab 1: Phổ điểm
    khung_pho_diem = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_pho_diem, text="Phổ điểm")
    tt["khung_pho_diem"] = khung_pho_diem

    # Tab 2: Tỷ lệ xếp loại
    khung_xep_loai = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_xep_loai, text="Tỷ lệ xếp loại")
    tt["khung_xep_loai"] = khung_xep_loai

    # Tab 3: So sánh lớp
    khung_so_sanh = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_so_sanh, text="So sánh lớp")
    
    # Thêm giao diện chọn lớp để so sánh
    hang_chon_lop = tk.Frame(khung_so_sanh, bg="white")
    hang_chon_lop.pack(fill="x", padx=10, pady=5)
    
    tk.Label(hang_chon_lop, text="Chọn lớp 1:", bg="white", font=(giao_dien.FONT, 10)).pack(side="left")
    tt["cb_lop_1"] = ttk.Combobox(hang_chon_lop, state="readonly", width=15, font=(giao_dien.FONT, 10))
    tt["cb_lop_1"].pack(side="left", padx=(5, 15))
    
    tk.Label(hang_chon_lop, text="Chọn lớp 2:", bg="white", font=(giao_dien.FONT, 10)).pack(side="left")
    tt["cb_lop_2"] = ttk.Combobox(hang_chon_lop, state="readonly", width=15, font=(giao_dien.FONT, 10))
    tt["cb_lop_2"].pack(side="left", padx=(5, 15))
    
    def bam_so_sanh():
        ve_bieu_do_so_sanh()
        
    giao_dien.tao_nut(hang_chon_lop, "So sánh", bam_so_sanh, giao_dien.MAU_XANH).pack(side="left", padx=10)
    
    # Khung chứa biểu đồ so sánh
    tt["khung_so_sanh_chart"] = tk.Frame(khung_so_sanh, bg="white")
    tt["khung_so_sanh_chart"].pack(fill="both", expand=True, padx=10, pady=10)

    # Tab 4: Theo dõi học sinh
    khung_theo_doi = tk.Frame(so_tab, bg="white")
    so_tab.add(khung_theo_doi, text="Theo dõi học sinh")
    
    khung_tb = tk.LabelFrame(khung_theo_doi, text=" Học sinh Tiến bộ (Tăng ≥ 0.5đ) ", 
                             bg="white", fg=giao_dien.MAU_XANH_LA, font=(giao_dien.FONT, 10, "bold"))
    khung_tb.pack(fill="both", expand=True, padx=10, pady=5)
    tt["bang_tien_bo"] = giao_dien.tao_bang(khung_tb, [
        ("ma_hs", "Mã HS", 80, "center"), ("ho_ten", "Họ tên", 180, "w"),
        ("hk1", "ĐTB HK1", 80, "center"), ("hk2", "ĐTB HK2", 80, "center"),
        ("chenh", "Tăng", 70, "center")
    ], chieu_cao=3)

    khung_gd = tk.LabelFrame(khung_theo_doi, text=" Học sinh Giảm điểm (Giảm ≥ 0.5đ) ", 
                             bg="white", fg=giao_dien.MAU_DO, font=(giao_dien.FONT, 10, "bold"))
    khung_gd.pack(fill="both", expand=True, padx=10, pady=5)
    tt["bang_giam_diem"] = giao_dien.tao_bang(khung_gd, [
        ("ma_hs", "Mã HS", 80, "center"), ("ho_ten", "Họ tên", 180, "w"),
        ("hk1", "ĐTB HK1", 80, "center"), ("hk2", "ĐTB HK2", 80, "center"),
        ("chenh", "Giảm", 70, "center")
    ], chieu_cao=3)

    khung_cd = tk.LabelFrame(khung_theo_doi, text=" Học sinh Chưa đạt cần hỗ trợ (ĐTB HK2 < 5.0) ", 
                             bg="white", fg=giao_dien.MAU_DO, font=(giao_dien.FONT, 10, "bold"))
    khung_cd.pack(fill="both", expand=True, padx=10, pady=5)
    tt["bang_chua_dat"] = giao_dien.tao_bang(khung_cd, [
        ("ma_hs", "Mã HS", 80, "center"), ("ho_ten", "Họ tên", 260, "w"),
        ("hk2", "ĐTB HK2", 80, "center")
    ], chieu_cao=3)

    # Lắng nghe sự kiện đổi Tab để cập nhật lại dữ liệu
    def khi_doi_tab(su_kien):
        tai_thong_ke()
    so_tab.bind("<<NotebookTabChanged>>", khi_doi_tab)

    tai_thong_ke()


def ve_bieu_do(khung, figure):
    for con in khung.winfo_children():
        con.destroy()
    canvas = FigureCanvasTkAgg(figure, master=khung)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


def cap_nhat_ds_lop_so_sanh():
    """Nạp danh sách lớp cho 2 ô Combobox so sánh."""
    nam_hoc_id = giao_dien.lay_id_combo(tt["bo_loc"]["nam_hoc"])
    ds_lop = quan_ly_lop.lay_ds_lop_cho_combo(nam_hoc_id)
    
    ds_ten = [ten for _, ten in ds_lop]
    
    tt["cb_lop_1"]["values"] = ds_ten
    tt["cb_lop_2"]["values"] = ds_ten
    
    if len(ds_ten) > 0:
        tt["cb_lop_1"].current(0)
    if len(ds_ten) > 1:
        tt["cb_lop_2"].current(1) # Mặc định chọn lớp thứ 2
    else:
        tt["cb_lop_2"].current(0)


def ve_bieu_do_so_sanh():
    """Vẽ biểu đồ so sánh 2 lớp đã chọn."""
    ten_lop_1 = tt["cb_lop_1"].get()
    ten_lop_2 = tt["cb_lop_2"].get()
    
    nam_hoc_id = giao_dien.lay_id_combo(tt["bo_loc"]["nam_hoc"])
    hoc_ky_id = giao_dien.lay_id_combo(tt["bo_loc"]["hoc_ky"])
    
    if not ten_lop_1 or not ten_lop_2 or nam_hoc_id is None or hoc_ky_id is None:
        return
        
    # Lấy ID lớp từ tên
    ds_lop = quan_ly_lop.lay_ds_lop_cho_combo(nam_hoc_id)
    lop1_id = None
    lop2_id = None
    for lop_id, ten in ds_lop:
        if ten == ten_lop_1: lop1_id = lop_id
        if ten == ten_lop_2: lop2_id = lop_id

    ds_lop_ve = []
    ds_dtb_ve = []
    
    # Tính điểm TB lớp 1
    df1 = lay_bang_diem_dataframe(lop1_id, hoc_ky_id, nam_hoc_id)
    df1_co_diem = df1[df1["dtb"].notna()]
    tb1 = df1_co_diem["dtb"].mean() if len(df1_co_diem) > 0 else 0
    ds_lop_ve.append(ten_lop_1)
    ds_dtb_ve.append(round(tb1, 2))
    
    # Tính điểm TB lớp 2 (nếu có)
    if lop2_id and lop2_id != lop1_id:
        df2 = lay_bang_diem_dataframe(lop2_id, hoc_ky_id, nam_hoc_id)
        df2_co_diem = df2[df2["dtb"].notna()]
        tb2 = df2_co_diem["dtb"].mean() if len(df2_co_diem) > 0 else 0
        ds_lop_ve.append(ten_lop_2)
        ds_dtb_ve.append(round(tb2, 2))

    fig3 = Figure(figsize=(6, 4), dpi=100)
    ax3 = fig3.add_subplot(111)
    
    # Màu xanh cho lớp 1, màu cam cho lớp 2
    mau_cot = ["#1565C0", "#EF6C00"] 
    
    bars3 = ax3.bar(ds_lop_ve, ds_dtb_ve, color=mau_cot[:len(ds_lop_ve)])
    ax3.set_title("So sánh Điểm trung bình học kỳ", fontweight="bold")
    ax3.set_ylabel("Điểm TB")
    
    # Ghi số điểm cụ thể trên đầu cột
    for bar in bars3:
        yval = bar.get_height()
        if yval > 0:
            ax3.text(bar.get_x() + bar.get_width()/2, yval + 0.05, "%.2f" % yval, ha="center", va="bottom", fontweight="bold")
            
    # Đặt giới hạn trục Y từ 0 đến 10 cho dễ nhìn
    ax3.set_ylim(0, 10.5)
    
    ve_bieu_do(tt["khung_so_sanh_chart"], fig3)


def tai_thong_ke():
    lop_id, hoc_ky_id, nam_hoc_id = quan_ly_lop.lay_gia_tri_bo_loc(tt["bo_loc"])
    if lop_id is None or hoc_ky_id is None:
        return

    df = lay_bang_diem_dataframe(lop_id, hoc_ky_id, nam_hoc_id)

    # Cập nhật danh sách lớp cho tab So sánh
    cap_nhat_ds_lop_so_sanh()
    ve_bieu_do_so_sanh()

    # ================= TAB 1: PHỔ ĐIỂM =================
    nhan, dem = pho_diem(df)
    fig1 = Figure(figsize=(6, 4), dpi=100)
    ax1 = fig1.add_subplot(111)
    bars1 = ax1.bar(nhan, dem, color="#1565C0")
    ax1.set_title("Phổ điểm ĐTBmhk (Số lượng HS theo khoảng điểm)")
    ax1.set_ylabel("Số học sinh")
    for bar in bars1:
        yval = bar.get_height()
        if yval > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, yval + 0.1, int(yval), ha="center", va="bottom", fontweight="bold")
    ve_bieu_do(tt["khung_pho_diem"], fig1)

    # ================= TAB 2: TỶ LỆ XẾP LOẠI (BIỂU ĐỒ TRÒN) =================
    dem_loai = thong_ke_xep_loai(df)
    fig2 = Figure(figsize=(6, 4), dpi=100)
    ax2 = fig2.add_subplot(111)
    
    ds_loai = ["Tốt", "Khá", "Đạt", "Chưa đạt"]
    ds_so = [dem_loai.get(k, 0) for k in ds_loai]
    mau = [MAU_XEP_LOAI[k] for k in ds_loai]
    
    ds_loai_loc = []
    ds_so_loc = []
    mau_loc = []
    for i in range(len(ds_loai)):
        if ds_so[i] > 0:
            ds_loai_loc.append(ds_loai[i])
            ds_so_loc.append(ds_so[i])
            mau_loc.append(mau[i])
            
    if len(ds_so_loc) > 0:
        ax2.pie(ds_so_loc, labels=ds_loai_loc, colors=mau_loc, autopct='%1.1f%%', 
                startangle=90, wedgeprops={'edgecolor': 'white', 'linewidth': 1.5},
                textprops={'fontsize': 11, 'fontweight': 'bold'})
        ax2.set_title("Tỷ lệ xếp loại học sinh", fontweight="bold", fontsize=12)
        ax2.axis('equal') 
    else:
        ax2.text(0.5, 0.5, "Chưa có dữ liệu điểm", ha='center', va='center', fontsize=12)
        ax2.axis('off')
    ve_bieu_do(tt["khung_xep_loai"], fig2)

    # ================= TAB 4: THEO DÕI HỌC SINH =================
    ds_tien_bo, ds_giam_diem, ds_chua_dat = lay_ds_tien_bo(lop_id, nam_hoc_id)
    
    giao_dien.xoa_bang(tt["bang_tien_bo"])
    if not ds_tien_bo:
        tt["bang_tien_bo"].insert("", "end", values=("", "(Không có học sinh nào)", "", "", ""))
    for dong in ds_tien_bo:
        tt["bang_tien_bo"].insert("", "end", values=(
            dong[0], dong[1], "%.2f" % dong[2], "%.2f" % dong[3], "+%.2f" % dong[4]))
        
    giao_dien.xoa_bang(tt["bang_giam_diem"])
    if not ds_giam_diem:
        tt["bang_giam_diem"].insert("", "end", values=("", "(Không có học sinh nào)", "", "", ""))
    for dong in ds_giam_diem:
        tt["bang_giam_diem"].insert("", "end", values=(
            dong[0], dong[1], "%.2f" % dong[2], "%.2f" % dong[3], "%.2f" % dong[4]))

    giao_dien.xoa_bang(tt["bang_chua_dat"])
    if not ds_chua_dat:
        tt["bang_chua_dat"].insert("", "end", values=("", "(Không có học sinh nào)", ""))
    for dong in ds_chua_dat:
        tt["bang_chua_dat"].insert("", "end", values=(
            dong[0], dong[1], "%.2f" % dong[2]))