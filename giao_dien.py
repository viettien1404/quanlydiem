# -*- coding: utf-8 -*-
"""
FILE: giao_dien.py
CHỨC NĂNG: Khung giao diện + các hàm dùng chung (nút, bảng, hộp thoại, thông báo).
"""

import tkinter as tk
from tkinter import ttk, messagebox

# -------- Màu & font --------
MAU_XANH = "#1565C0"
MAU_XANH_DAM = "#0D47A1"
MAU_XANH_NHAT = "#E3F2FD"
MAU_NEN = "#F5F8FC"
MAU_TRANG = "#FFFFFF"
MAU_CHU = "#212121"
MAU_DO = "#C62828"
MAU_XANH_LA = "#2E7D32"
MAU_CAM = "#EF6C00"
FONT = "Segoe UI"

dung_chung = {
    "cua_so": None,
    "khung_noi_dung": None,
    "nut_menu": {},
    "thanh_trang_thai": None,
    "ds_trang": [],
}


# -------- Cửa sổ chính --------
def tao_cua_so_chinh():
    cua_so = tk.Tk()
    cua_so.title("TINHOC SCORE - Quản lý điểm Tin học (TT22/2021)")
    cua_so.geometry("1250x740")
    cua_so.minsize(1050, 660)
    cua_so.configure(bg=MAU_NEN)
    dung_chung["cua_so"] = cua_so
    cai_dat_style()
    return cua_so


def cai_dat_style():
    kieu = ttk.Style()
    kieu.theme_use("clam")
    kieu.configure("Treeview", background="white", fieldbackground="white",
                   rowheight=27, font=(FONT, 10), borderwidth=0)
    kieu.configure("Treeview.Heading", background=MAU_XANH, foreground="white",
                   font=(FONT, 10, "bold"), relief="flat", padding=5)
    kieu.map("Treeview.Heading", background=[("active", MAU_XANH_DAM)])
    kieu.map("Treeview", background=[("selected", "#BBDEFB")],
             foreground=[("selected", "black")])
    kieu.map("TCombobox", fieldbackground=[("readonly", "white")])
    kieu.configure("TNotebook", background=MAU_NEN)
    kieu.configure("TNotebook.Tab", padding=(16, 6), font=(FONT, 10, "bold"))
    kieu.map("TNotebook.Tab", background=[("selected", MAU_XANH)],
             foreground=[("selected", "white")])


def xay_dung_giao_dien(cua_so, ds_trang):
    dung_chung["ds_trang"] = ds_trang

    thanh_menu = tk.Frame(cua_so, bg=MAU_XANH_DAM, width=235)
    thanh_menu.pack(side="left", fill="y")
    thanh_menu.pack_propagate(False)

    tk.Label(thanh_menu, text="TINHOC SCORE", bg=MAU_XANH_DAM, fg="white",
             font=(FONT, 18, "bold")).pack(pady=(25, 0))
    tk.Label(thanh_menu, text="Quản lý điểm - TT22/2021", bg=MAU_XANH_DAM,
             fg="#BBDEFB", font=(FONT, 10)).pack(pady=(0, 20))

    for ten_trang, ham_hien_thi in ds_trang:
        nut = tk.Button(thanh_menu, text="   " + ten_trang, anchor="w",
                        bg=MAU_XANH_DAM, fg="white", relief="flat",
                        font=(FONT, 11), padx=10, pady=10, cursor="hand2",
                        activebackground=MAU_XANH, activeforeground="white",
                        command=lambda t=ten_trang: hien_trang(t))
        nut.pack(fill="x")
        dung_chung["nut_menu"][ten_trang] = nut

    nut_thoat = tk.Button(thanh_menu, text="   Thoát", anchor="w",
                          bg="#B71C1C", fg="white", relief="flat",
                          font=(FONT, 11), padx=10, pady=10, cursor="hand2",
                          activebackground="#D32F2F", activeforeground="white",
                          command=cua_so.destroy)
    nut_thoat.pack(side="bottom", fill="x")

    vung_phai = tk.Frame(cua_so, bg=MAU_NEN)
    vung_phai.pack(side="left", fill="both", expand=True)

    thanh_trang_thai = tk.Label(vung_phai, text="Sẵn sàng", anchor="w",
                                bg="#E8EEF7", fg="#37474F", font=(FONT, 9), padx=10)
    thanh_trang_thai.pack(side="bottom", fill="x")
    dung_chung["thanh_trang_thai"] = thanh_trang_thai

    khung_noi_dung = tk.Frame(vung_phai, bg=MAU_NEN)
    khung_noi_dung.pack(side="top", fill="both", expand=True, padx=20, pady=15)
    dung_chung["khung_noi_dung"] = khung_noi_dung


def xoa_noi_dung(khung):
    for thanh_phan in khung.winfo_children():
        thanh_phan.destroy()


def hien_trang(ten_trang):
    for ten_nut in dung_chung["nut_menu"]:
        nut = dung_chung["nut_menu"][ten_nut]
        nut.config(bg=MAU_XANH if ten_nut == ten_trang else MAU_XANH_DAM)
    khung = dung_chung["khung_noi_dung"]
    xoa_noi_dung(khung)
    for ten, ham_hien_thi in dung_chung["ds_trang"]:
        if ten == ten_trang:
            ham_hien_thi(khung)
    hien_trang_thai("Sẵn sàng")


def hien_trang_thai(noi_dung):
    dung_chung["thanh_trang_thai"].config(text=noi_dung)


# -------- Thông báo --------
def thong_bao_thanh_cong(noi_dung, cua_so_cha=None):
    messagebox.showinfo("Thành công", noi_dung, parent=cua_so_cha or dung_chung["cua_so"])
    hien_trang_thai(noi_dung)


def thong_bao_loi(noi_dung, cua_so_cha=None):
    messagebox.showerror("Lỗi", noi_dung, parent=cua_so_cha or dung_chung["cua_so"])


def thong_bao_canh_bao(noi_dung, cua_so_cha=None):
    messagebox.showwarning("Chú ý", noi_dung, parent=cua_so_cha or dung_chung["cua_so"])


def hoi_xac_nhan(noi_dung):
    return messagebox.askyesno("Xác nhận", noi_dung, parent=dung_chung["cua_so"])


# -------- Thành phần giao diện --------
def tao_tieu_de(khung, chu):
    nhan = tk.Label(khung, text=chu, bg=MAU_NEN, fg=MAU_XANH_DAM,
                    font=(FONT, 20, "bold"), anchor="w")
    nhan.pack(fill="x", pady=(0, 10))
    return nhan


def tao_khung_ngang(khung):
    hang = tk.Frame(khung, bg=MAU_NEN)
    hang.pack(fill="x", pady=5)
    return hang


def tao_nhan(khung, chu, dam=False):
    kieu_chu = (FONT, 10, "bold") if dam else (FONT, 10)
    return tk.Label(khung, text=chu, bg=MAU_NEN, fg=MAU_CHU, font=kieu_chu)


def tao_nut(khung, chu, lenh, mau=MAU_XANH):
    return tk.Button(khung, text=chu, command=lenh, bg=mau, fg="white",
                     relief="flat", font=(FONT, 10, "bold"), padx=14, pady=6,
                     cursor="hand2", activebackground=MAU_XANH_DAM,
                     activeforeground="white")


def tao_o_tim_kiem(khung, ham_tim):
    tao_nhan(khung, "Tìm kiếm:", True).pack(side="left", padx=(0, 5))
    o_tim = ttk.Entry(khung, width=28, font=(FONT, 10))
    o_tim.pack(side="left", padx=(0, 15))
    o_tim.bind("<KeyRelease>", lambda su_kien: ham_tim())
    return o_tim


def tao_bang(khung, ds_cot, chieu_cao=None):
    khung_bang = tk.Frame(khung, bg=MAU_NEN)
    khung_bang.pack(fill="both", expand=True, pady=5)

    ds_khoa = [cot[0] for cot in ds_cot]
    if chieu_cao is None:
        bang = ttk.Treeview(khung_bang, columns=ds_khoa, show="headings", selectmode="browse")
    else:
        bang = ttk.Treeview(khung_bang, columns=ds_khoa, show="headings",
                            selectmode="browse", height=chieu_cao)

    for cot in ds_cot:
        bang.heading(cot[0], text=cot[1])
        bang.column(cot[0], width=cot[2], anchor=cot[3])

    thanh_cuon = ttk.Scrollbar(khung_bang, orient="vertical", command=bang.yview)
    bang.configure(yscrollcommand=thanh_cuon.set)
    thanh_cuon.pack(side="right", fill="y")
    bang.pack(side="left", fill="both", expand=True)
    return bang


def xoa_bang(bang):
    for dong in bang.get_children():
        bang.delete(dong)


def lay_dong_chon(bang):
    ds_chon = bang.selection()
    if len(ds_chon) == 0:
        return None
    return ds_chon[0]


# -------- Combo có gắn id --------
def tao_combo(khung, ds_muc, do_rong=20):
    o_chon = ttk.Combobox(khung, state="readonly", width=do_rong, font=(FONT, 10))
    dat_ds_combo(o_chon, ds_muc)
    return o_chon


def dat_ds_combo(o_chon, ds_muc):
    ds_id = [muc[0] for muc in ds_muc]
    ds_chu = [muc[1] for muc in ds_muc]
    o_chon.ds_id = ds_id
    o_chon["values"] = ds_chu
    if len(ds_chu) > 0:
        o_chon.current(0)
    else:
        o_chon.set("")


def lay_id_combo(o_chon):
    vi_tri = o_chon.current()
    if vi_tri < 0:
        return None
    return o_chon.ds_id[vi_tri]


def chon_id_combo(o_chon, ma_id):
    if ma_id in o_chon.ds_id:
        o_chon.current(o_chon.ds_id.index(ma_id))


# -------- Hộp thoại nhập --------
def hop_thoai_nhap(tieu_de, ds_truong, gia_tri, ham_luu, mo_ta=""):
    """
    ds_truong: [(khóa, nhãn, kiểu, lựa chọn), ...]
      kiểu = "text"  -> ô nhập chữ
      kiểu = "combo" -> ô chọn (lựa chọn là list chữ)
    ham_luu: hàm nhận dict -> trả (True/False, thông báo)
    """
    cua_so = tk.Toplevel(dung_chung["cua_so"])
    cua_so.title(tieu_de)
    cua_so.configure(bg="white")
    cua_so.resizable(False, False)
    cua_so.transient(dung_chung["cua_so"])

    tk.Label(cua_so, text=tieu_de, bg="white", fg=MAU_XANH_DAM,
             font=(FONT, 14, "bold")).grid(row=0, column=0, columnspan=2,
                                           padx=20, pady=(15, 5), sticky="w")
    hang = 1
    if mo_ta != "":
        tk.Label(cua_so, text=mo_ta, bg="white", fg="#455A64", font=(FONT, 9),
                 wraplength=430, justify="left").grid(row=hang, column=0, columnspan=2,
                                                      padx=20, pady=5, sticky="w")
        hang = hang + 1

    cac_o_nhap = {}
    o_dau_tien = None
    for khoa, nhan, kieu, lua_chon in ds_truong:
        tk.Label(cua_so, text=nhan, bg="white", font=(FONT, 10)).grid(
            row=hang, column=0, padx=(20, 10), pady=6, sticky="w")
        if kieu == "combo":
            o_nhap = ttk.Combobox(cua_so, values=lua_chon, state="readonly",
                                  width=32, font=(FONT, 10))
            gia_tri_cu = gia_tri.get(khoa, "")
            if gia_tri_cu in lua_chon:
                o_nhap.set(gia_tri_cu)
            elif len(lua_chon) > 0:
                o_nhap.current(0)
        else:
            o_nhap = ttk.Entry(cua_so, width=35, font=(FONT, 10))
            o_nhap.insert(0, str(gia_tri.get(khoa, "")))
        o_nhap.grid(row=hang, column=1, padx=(0, 20), pady=6)
        cac_o_nhap[khoa] = o_nhap
        if o_dau_tien is None:
            o_dau_tien = o_nhap
        hang = hang + 1

    ket_qua = {"da_luu": False}

    def bam_luu(su_kien=None):
        gia_tri_moi = {k: cac_o_nhap[k].get().strip() for k in cac_o_nhap}
        thanh_cong, thong_bao = ham_luu(gia_tri_moi)
        if thanh_cong:
            ket_qua["da_luu"] = True
            cua_so.destroy()
            thong_bao_thanh_cong(thong_bao)
        else:
            thong_bao_loi(thong_bao, cua_so)

    khung_nut = tk.Frame(cua_so, bg="white")
    khung_nut.grid(row=hang, column=0, columnspan=2, pady=15)
    tao_nut(khung_nut, "Lưu", bam_luu, MAU_XANH).pack(side="left", padx=8)
    tao_nut(khung_nut, "Hủy", cua_so.destroy, "#78909C").pack(side="left", padx=8)

    cua_so.bind("<Return>", bam_luu)
    cua_so.bind("<Escape>", lambda e: cua_so.destroy())

    cua_so.update_idletasks()
    goc = dung_chung["cua_so"]
    x = goc.winfo_x() + (goc.winfo_width() - cua_so.winfo_width()) // 2
    y = goc.winfo_y() + (goc.winfo_height() - cua_so.winfo_height()) // 3
    cua_so.geometry("+" + str(max(x, 0)) + "+" + str(max(y, 0)))

    cua_so.grab_set()
    if o_dau_tien is not None:
        o_dau_tien.focus_set()
    cua_so.wait_window()
    return ket_qua["da_luu"]