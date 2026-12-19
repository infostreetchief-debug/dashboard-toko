import streamlit as st
import pandas as pd

st.set_page_config(page_title="Dashboard Toko", layout="wide")
st.title("Dashboard Toko Streetchief")


@st.cache_data(ttl=300)
def muat_data(url):
    return pd.read_csv(url)


try:
    df = muat_data(st.secrets["URL_PENJUALAN"])
except Exception:
    st.error("Data gagal dimuat. Cek link di Secrets.")
    st.stop()

st.success(f"Data berhasil dimuat: {len(df)} baris")

st.subheader("Judul kolom")
st.write(list(df.columns))

st.subheader("Data")
st.dataframe(df)
