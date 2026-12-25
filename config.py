# =====================================================
# KONFIGURASI GOOGLE SHEETS & GOOGLE FORM
# =====================================================

SPREADSHEET_ID = "1HnwbTiM4vmd81bxWivdDBHtR0HH6mYxrhAGAFCv4TfE"

# Ganti SHEET_GID ke gid tab "INPUT GITHUB" (bisa juga diubah langsung di UI Streamlit)
SHEET_GID = "532859123"
SHEET_NAME = "INPUT GITHUB"
HEADER_ROW_INDEX = 3  # Baris ke-4 di Google Sheets (0-based: skip 3 baris atas)

SHEET_CSV_URL = (
    f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}"
    f"/export?format=csv&gid={SHEET_GID}"
)

FORM_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLScXDpuNK4OG_Wjh95aSmMgRdd6yZBxTyNj5SICOdDCd_ms_Bg"
    "/formResponse"
)

# Mapping field berdasarkan capture Payload formResponse
ENTRY = {
    "nama_cso": "entry.2074426067",                 # Nama Lengkap CSO (Kolom B)
    "no_tiket": "entry.712457489",                   # No Tiket (Kolom D)
    "keterangan": "entry.1311858446",                 # Keterangan (Kolom J)
    "tanggal_year": "entry.1878875384_year",          # Tanggal dan Waktu - YYYY (Kolom C)
    "tanggal_month": "entry.1878875384_month",        # Tanggal dan Waktu - MM (Kolom C)
    "tanggal_day": "entry.1878875384_day",            # Tanggal dan Waktu - DD (Kolom C)
    "sbu": "entry.1355149165",                        # SBU (Kolom H)
    "sumber_kanal": "entry.1998621588",               # Sumber Kanal (Kolom I)
    "site": "entry.1242228042",                       # SITE (Kolom A)
    "site_sentinel": "entry.1242228042_sentinel",
    "layanan_tujuan": "entry.245507193",              # Layanan Tujuan (Kolom E)
    "layanan_tujuan_sentinel": "entry.245507193_sentinel",
    "kategori_back_office": "entry.2137372116",       # Kategori Laporan Back Office (Kolom F)
    "kategori_back_office_sentinel": "entry.2137372116_sentinel",
    "kategori_advance_solver": "entry.1195885372",    # Kategori Laporan Advance Solver (Kolom G)
    "kategori_advance_solver_sentinel": "entry.1195885372_sentinel",
}

# Daftar pilihan valid SBU sesuai format yang Anda minta
SBU_OPTIONS = [
    "REG. BALI DAN NUSRA",
    "REG. BALI DAN NUSA TENGGARA",
    "REG. KALIMANTAN",
    "REG. SULAWESI DAN IBT",
    "REG. SULAWESI DAN INDONESIA TIMUR",
    "REG. SUMATERA BAGIAN SELATAN",
    "REG. SUMATERA BAGIAN TENGAH",
    "REG. SUMATERA BAGIAN UTARA",
    "REG. JAKARTA & BANTEN",
    "REG. JAWA BAGIAN TIMUR",
    "REG. JAWA BAGIAN TENGAH",
    "REG. JAWA BAGIAN BARAT",
]

# Normalisasi otomatis & vs DAN
SBU_ALIAS = {
    "BALI & NUSRA": "REG. BALI DAN NUSRA",
    "REG. BALI & NUSRA": "REG. BALI DAN NUSRA",
    "BALI & NUSA TENGGARA": "REG. BALI DAN NUSA TENGGARA",
    "REG. BALI & NUSA TENGGARA": "REG. BALI DAN NUSA TENGGARA",
    "SULAWESI & IBT": "REG. SULAWESI DAN IBT",
    "REG. SULAWESI & IBT": "REG. SULAWESI DAN IBT",
    "SULAWESI & INDONESIA TIMUR": "REG. SULAWESI DAN INDONESIA TIMUR",
    "REG. SULAWESI & INDONESIA TIMUR": "REG. SULAWESI DAN INDONESIA TIMUR",
    "KALIMANTAN": "REG. KALIMANTAN",
    "SUMATERA BAGIAN SELATAN": "REG. SUMATERA BAGIAN SELATAN",
    "SUMATERA BAGIAN TENGAH": "REG. SUMATERA BAGIAN TENGAH",
    "SUMATERA BAGIAN UTARA": "REG. SUMATERA BAGIAN UTARA",
    "JAKARTA & BANTEN": "REG. JAKARTA & BANTEN",
    "JAWA BAGIAN TIMUR": "REG. JAWA BAGIAN TIMUR",
    "JAWA BAGIAN TENGAH": "REG. JAWA BAGIAN TENGAH",
    "JAWA BAGIAN BARAT": "REG. JAWA BAGIAN BARAT",
}
