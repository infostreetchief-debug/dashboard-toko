import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Dasbor Toko", layout="wide")
st.title("Dasbor Toko Streetchief")


def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")


def ke_angka(seri):
    bersih = (
        seri.astype(str)
        .str.replace("Rp", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
    )
    return pd.to_numeric(bersih, errors="coerce")


@st.cache_data(ttl=300)
def muat_data(url):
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


try:
    df = muat_data(st.secrets["URL_PENJUALAN"])
except Exception:
    st.error("Data gagal dimuat. Cek link di Secrets.")
    st.stop()

if df is None or df.empty:
    st.error("Baris judul 'Tanggal' tidak ditemukan atau data kosong.")
    st.stop()

k1, k2, k3 = st.columns(3)
k1.metric("Total Penjualan", rp(df["Total Penjualan"].sum()))
k2.metric("Barang Terjual", f"{df['Qty Terjual'].sum():,.0f}".replace(",", "."))
k3.metric("Jumlah Transaksi", len(df))

st.subheader("Barang terlaris (berdasarkan jumlah terjual)")
terlaris = (
    df.groupby("Nama Barang")["Qty Terjual"].sum().sort_values(ascending=False).head(10)
)
st.bar_chart(terlaris, horizontal=True)

st.subheader("Omset per barang")
omset = (
    df.groupby("Nama Barang")["Total Penjualan"].sum().sort_values(ascending=False).head(10)
)
st.bar_chart(omset, horizontal=True)

st.subheader("Omset per hari")
harian = (
    df.groupby("Tanggal", as_index=False)["Total Penjualan"]
    .sum()
    .sort_values("Tanggal")
)
harian["Tanggal"] = harian["Tanggal"].dt.strftime("%d/%m")
grafik = (
    alt.Chart(harian)
    .mark_bar()
    .encode(
        x=alt.X(
            "Tanggal:O",
            sort=None,
            title="Tanggal",
            axis=alt.Axis(labelAngle=-45),
        ),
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
st.divider()
st.subheader("Stok barang")
try:
    stok_mentah = pd.read_csv(st.secrets["URL_STOK"], header=None, dtype=str)
    st.dataframe(
        stok_mentah.fillna("").astype(str),
        use_container_width=True,
        hide_index=True,
    )
except Exception:
    st.error("Data stok gagal dimuat. Cek URL_STOK di Secrets.")
