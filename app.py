import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Dasbor Toko", layout="wide")
st.title("Dasbor Toko Streetchief")

BIAYA_USAHA = [
    "HPP", "Gaji", "Listrik Internet PDAM", "BPJS Kes", "Operasional",
    "Pemasaran", "Transport", "Pemeliharaan", "Sewa", "Administrasi & Umum",
    "Pajak", "Biaya Lain-lain",
]
MODEL_AI = "gemini-3.8-flash"


# ---------- Fungsi bantu ----------
def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")


def rp_s(x):
    return ("-" if x < 0 else "") + rp(abs(x))


def ke_angka(seri):
    bersih = (
        seri.astype(str)
        .str.replace("Rp", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
    )
    return pd.to_numeric(bersih, errors="coerce")


def kelompok(ket):
    if ket == "Pendapatan":
        return "Pendapatan"
    if ket in BIAYA_USAHA:
        return "Biaya usaha"
    return "Non-usaha"


def ambil(fungsi, nama_secret, pesan):
    try:
        hasil = fungsi(st.secrets[nama_secret])
    except Exception:
        hasil = None
    if hasil is None or hasil.empty:
        st.error(pesan)
        return None
    return hasil


# ---------- Muat data ----------
@st.cache_data(ttl=300)
def muat_penjualan(url):
    mentah = pd.read_csv(url, header=None, dtype=str)
    cari = mentah.apply(lambda r: r.str.strip().eq("Tanggal").any(), axis=1)
    if not cari.any():
        return None
    baris_judul = cari[cari].index[0]
    df = mentah.iloc[baris_judul + 1:].copy()
    df.columns = mentah.iloc[baris_judul].astype(str).str.strip()
    df = df.loc[:, ~df.columns.isin(["nan", ""])]
    df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="coerce")
    df = df.dropna(subset=["Tanggal"])
    for kolom in ["Qty Terjual", "Harga Satuan", "Total Penjualan"]:
        df[kolom] = ke_angka(df[kolom])
    return df


@st.cache_data(ttl=300)
def muat_stok(url):
    mentah = pd.read_csv(url, header=None, dtype=str)
    cari = mentah.apply(lambda r: r.str.strip().eq("Kode Barang").any(), axis=1)
    if not cari.any():
        return None
    baris_judul = cari[cari].index[0]
    stok = mentah.iloc[baris_judul + 1:].copy()
    stok.columns = mentah.iloc[baris_judul].astype(str).str.strip()
    kolom = [
        "Kode Barang", "Nama Barang", "Kategori", "Satuan", "Harga Beli",
        "Harga Jual", "Min. Stok", "Stok Awal", "Barang Masuk", "Terjual",
        "Stok Tersedia", "Return Berjalan", "Sedang Diproduksi", "Nilai Stok",
        "Status Stok",
    ]
    stok = stok[kolom].dropna(subset=["Kode Barang"])
    for k in ["Harga Beli", "Harga Jual", "Nilai Stok"]:
        stok[k] = ke_angka(stok[k])
    for k in ["Min. Stok", "Stok Awal", "Barang Masuk", "Terjual",
              "Stok Tersedia", "Return Berjalan", "Sedang Diproduksi"]:
        stok[k] = pd.to_numeric(stok[k], errors="coerce")
    return stok


@st.cache_data(ttl=300)
def muat_keuangan(url):
    k = pd.read_csv(url, dtype=str)
    k.columns = [str(c).strip() for c in k.columns]
    k["Tanggal"] = pd.to_datetime(k["Tanggal"], errors="coerce")
    k = k.dropna(subset=["Tanggal"])
    for c in ["Pemasukan", "Pengeluaran", "Saldo"]:
        k[c] = ke_angka(k[c]).fillna(0)
    k["Keterangan"] = k["Keterangan"].fillna("").str.strip()
    k["Kelompok"] = k["Keterangan"].apply(kelompok)
    return k


tab_jual, tab_stok, tab_keu, tab_ai = st.tabs(
    ["Penjualan", "Stok", "Keuangan", "Tanya AI"]
)

# ---------- Tab Penjualan ----------
with tab_jual:
    df = ambil(muat_penjualan, "URL_PENJUALAN",
               "Data penjualan gagal dimuat. Cek URL_PENJUALAN di Secrets.")
    if df is not None:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Penjualan", rp(df["Total Penjualan"].sum()))
        k2.metric("Barang Terjual", f"{df['Qty Terjual'].sum():,.0f}".replace(",", "."))
        k3.metric("Jumlah Transaksi", len(df))
        k4.metric("Rata-rata per Transaksi", rp(df["Total Penjualan"].mean()))

        st.subheader("Barang terlaris (berdasarkan jumlah terjual)")
        terlaris = (
            df.groupby("Nama Barang")["Qty Terjual"].sum()
            .sort_values(ascending=False).head(10)
        )
        st.bar_chart(terlaris, horizontal=True)

        st.subheader("Omset per barang")
        omset = (
            df.groupby("Nama Barang")["Total Penjualan"].sum()
            .sort_values(ascending=False).head(10)
        )
        st.bar_chart(omset, horizontal=True)

        st.subheader("Omset per hari")
        harian = (
            df.groupby("Tanggal", as_index=False)["Total Penjualan"].sum()
            .sort_values("Tanggal")
        )
        harian["Tanggal"] = harian["Tanggal"].dt.strftime("%d/%m")
        grafik = (
            alt.Chart(harian)
            .mark_bar()
            .encode(
                x=alt.X("Tanggal:O", sort=None, title="Tanggal",
                        axis=alt.Axis(labelAngle=-45)),
                y=alt.Y("Total Penjualan:Q", title="Omset (Rp)"),
            )
        )
        st.altair_chart(grafik, use_container_width=True)

        st.subheader("Data transaksi")
        tampil = df.copy()
        tampil.columns = [str(c) for c in tampil.columns]
        tampil = tampil.loc[:, tampil.columns != "nan"]
        tampil["Tanggal"] = tampil["Tanggal"].dt.strftime("%d/%m/%Y")
        for kolom in ["Harga Satuan", "Total Penjualan"]:
            tampil[kolom] = tampil[kolom].apply(rp)
        tampil = tampil.fillna("").astype(str)
        st.dataframe(tampil, use_container_width=True, hide_index=True)

# ---------- Tab Stok ----------
with tab_stok:
    stok = ambil(muat_stok, "URL_STOK",
                 "Data stok gagal dimuat. Cek URL_STOK di Secrets.")
    if stok is not None:
        s1, s2, s3 = st.columns(3)
        s1.metric("Jumlah Barang", len(stok))
        s2.metric("Total Unit Tersedia", f"{stok['Stok Tersedia'].sum():,.0f}".replace(",", "."))
