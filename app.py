import json
import random
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from config import ENTRY, FORM_URL, SBU_ALIAS, SBU_OPTIONS, SHEET_CSV_URL

PROGRESS_FILE = "progress_eskal.json"

REQUIRED_COLS = [
    "SITE",
    "Nama Lengkap CSO",
    "Tanggal dan Waktu",
    "No Tiket",
    "Layanan Tujuan",
    "SBU",
    "Sumber Kanal",
]


def load_progress():
    try:
        if Path(PROGRESS_FILE).exists():
            with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                return int(json.load(f).get("last_success", 0))
    except Exception:
        pass
    return 0


def save_progress(row_number):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump({"last_success": int(row_number)}, f)


def clean(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def resolve_sbu(raw_value):
    raw = clean(raw_value).upper()
    if raw in ("", "-", "#N/A", "N/A"):
        return "", False
    normalized = SBU_ALIAS.get(raw, raw)
    if normalized in SBU_OPTIONS:
        return normalized, True
    if not normalized.startswith("REG."):
        candidate = f"REG. {normalized}"
        if candidate in SBU_OPTIONS:
            return candidate, True
    return normalized, False


def build_payload(row, manual_sbu=None):
    site_val = clean(row.get("SITE", ""))
    layanan_val = clean(row.get("Layanan Tujuan", ""))
    kat_bo_val = clean(row.get("Kategori Laporan Back Office", ""))
    kat_adv_val = clean(row.get("Kategori Laporan Advance Solver", ""))

    sbu_val = manual_sbu if manual_sbu else resolve_sbu(row.get("SBU", ""))[0]

    payload = {
        ENTRY["nama_cso"]: clean(row.get("Nama Lengkap CSO", "")),
        ENTRY["no_tiket"]: clean(row.get("No Tiket", "")),
        ENTRY["keterangan"]: clean(row.get("Keterangan", "")),
        ENTRY["sbu"]: sbu_val,
        ENTRY["sumber_kanal"]: clean(row.get("Sumber Kanal", "")),
        ENTRY["site"]: site_val,
        ENTRY["site_sentinel"]: "",
        ENTRY["layanan_tujuan"]: layanan_val,
        ENTRY["layanan_tujuan_sentinel"]: "",
        ENTRY["kategori_back_office"]: kat_bo_val,
        ENTRY["kategori_back_office_sentinel"]: "",
        ENTRY["kategori_advance_solver"]: kat_adv_val,
        ENTRY["kategori_advance_solver_sentinel"]: "",
        "fvv": "1",
        "pageHistory": "0",
    }

    tgl_raw = clean(row.get("Tanggal dan Waktu", ""))
    if tgl_raw:
        try:
            dt = pd.to_datetime(tgl_raw, dayfirst=True)
            payload[ENTRY["tanggal_year"]] = dt.strftime("%Y")
            payload[ENTRY["tanggal_month"]] = str(int(dt.strftime("%m")))
            payload[ENTRY["tanggal_day"]] = str(int(dt.strftime("%d")))
        except Exception:
            pass

    return payload


def submit_form(session, payload):
    last_error = ""
    for _ in range(3):
        try:
            response = session.post(
                FORM_URL,
                data=payload,
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Referer": FORM_URL.replace("formResponse", "viewform"),
                },
                timeout=60,
            )
            if response.status_code in (200, 302):
                return True, ""
            last_error = f"HTTP {response.status_code}"
        except Exception as e:
            last_error = str(e)
        time.sleep(3)
    return False, last_error


st.set_page_config(page_title="Eskal CSO Importer", layout="wide")
st.title("Google Sheets (LEMBAR INPUT) → Google Form")

col1, col2 = st.columns(2)
with col1:
    if st.button("Reset Progress"):
        save_progress(0)
        st.success("Progress berhasil direset")
with col2:
    st.info(f"Last Success Row : {load_progress()}")

min_delay = st.number_input("Min Delay (detik)", min_value=1, max_value=60, value=5)
max_delay = st.number_input("Max Delay (detik)", min_value=1, max_value=120, value=15)

sumber = st.radio(
    "Sumber Data",
    ["Tarik langsung dari Google Sheets", "Upload file Excel (.xlsx)"],
    horizontal=True,
)

df = None
if sumber == "Tarik langsung dari Google Sheets":
    col_load, col_refresh = st.columns([1, 1])
    with col_load:
        load_clicked = st.button("Muat Data dari Google Sheets")
    with col_refresh:
        refresh_clicked = st.button("Refresh Data")

    if refresh_clicked:
        st.session_state["sheet_df"] = pd.read_csv(SHEET_CSV_URL)
    elif load_clicked and "sheet_df" not in st.session_state:
        try:
            st.session_state["sheet_df"] = pd.read_csv(SHEET_CSV_URL)
        except Exception as e:
            st.error(f"Gagal membaca Google Sheets: {e}")

    df = st.session_state.get("sheet_df")
else:
    file = st.file_uploader("Upload Excel", type=["xlsx"])
    if file:
        df = pd.read_excel(file, engine="openpyxl")

if df is not None:
    st.dataframe(df.head(10))

    missing_cols = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing_cols:
        st.error(f"Kolom tidak ditemukan: {missing_cols}")
        st.stop()

    df = df[df["No Tiket"].apply(lambda x: clean(x) != "")].reset_index(drop=True)
    st.write(f"Total Baris Valid : {len(df)}")

    manual_sbu_map = {}
    sbu_issues = []
    for idx, row in df.iterrows():
        _, ok = resolve_sbu(row.get("SBU", ""))
        if not ok:
            sbu_issues.append((idx, clean(row.get("No Tiket", "")), clean(row.get("SBU", ""))))

    if sbu_issues:
        st.warning(f"Ada {len(sbu_issues)} baris dengan SBU kosong / #N/A / tidak cocok:")
        for idx, tiket, raw_sbu in sbu_issues:
            chosen = st.selectbox(
                f"Baris {idx + 1} | Tiket: {tiket} (awal: '{raw_sbu}')",
                options=[""] + SBU_OPTIONS,
                key=f"sbu_{idx}",
            )
            if chosen:
                manual_sbu_map[idx] = chosen

    if st.button("START IMPORT"):
        start_row = load_progress()
        session = requests.Session()
        progress_bar = st.progress(0)
        status_box = st.empty()

        success, failed = 0, 0
        for idx in range(start_row, len(df)):
            row = df.iloc[idx]
            payload = build_payload(row, manual_sbu=manual_sbu_map.get(idx))
            ok, err = submit_form(session, payload)

            if ok:
                save_progress(idx + 1)
                success += 1
                status_box.success(f"✓ {row['No Tiket']}")
            else:
                failed += 1
                status_box.error(f"✗ {row['No Tiket']} | {err}")

            progress_bar.progress((idx + 1) / len(df))
            if idx < len(df) - 1:
                time.sleep(random.randint(min_delay, max_delay))

        st.success(f"Import selesai — Berhasil: {success} | Gagal: {failed}")
