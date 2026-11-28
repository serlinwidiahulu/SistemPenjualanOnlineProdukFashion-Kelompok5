import json
import os
from datetime import datetime

DATA_FILE = "database_toko.json"

# Produk / kategori non-fashion yang otomatis dibersihkan dari data lama
KATEGORI_NON_FASHION = {"elektronik"}
NAMA_NON_FASHION = {"laptop pro 14", "headphone wireless anc"}

# Kategori yang benar untuk produk bawaan, dan stok bawaan (juga dipakai untuk memperbarui data lama)
KATEGORI_PRODUK_BENAR = {
    "kemeja flanel kasual": "Atasan",
    "dress midi floral": "Dress",
    "tas selempang wanita": "Aksesoris",
}
STOK_BAWAAN = {
    "kemeja flanel kasual": 50,
    "dress midi floral": 40,
    "tas selempang wanita": 30,
}
VERSI_DATA = 3

# Produk fashion tambahan (otomatis ditambahkan satu kali ke data lama maupun baru)
# Format: (nama, kategori, harga, stok)
PRODUK_TAMBAHAN = [
    # Atasan
    ("Blouse Satin Elegan", "Atasan", 165000, 40),
    ("Kaos Oversize Basic", "Atasan", 95000, 60),
    ("Cardigan Rajut Soft", "Atasan", 195000, 35),
    ("Kemeja Linen Putih", "Atasan", 175000, 40),
    ("Sweater Crop Rajut", "Atasan", 185000, 30),
    ("Tunik Batik Modern", "Atasan", 215000, 25),
    ("Blazer Kerja Wanita", "Atasan", 325000, 20),
    # Bawahan
    ("Celana Kulot Linen", "Bawahan", 155000, 45),
    ("Rok Plisket Midi", "Bawahan", 145000, 40),
    ("Jeans High Waist", "Bawahan", 245000, 35),
    ("Celana Kain Formal", "Bawahan", 205000, 30),
    ("Rok Mini Denim", "Bawahan", 165000, 30),
    ("Celana Palazzo Crinkle", "Bawahan", 135000, 50),
    ("Rok Span Panjang", "Bawahan", 125000, 40),
    # Aksesoris
    ("Scarf Pashmina Voal", "Aksesoris", 85000, 60),
    ("Topi Bucket Kasual", "Aksesoris", 75000, 50),
    ("Ikat Pinggang Kulit", "Aksesoris", 120000, 40),
    ("Kacamata Fashion", "Aksesoris", 110000, 35),
    ("Dompet Wanita Panjang", "Aksesoris", 195000, 30),
    ("Jam Tangan Wanita Minimalis", "Aksesoris", 350000, 20),
    ("Kalung Mutiara Sintetis", "Aksesoris", 90000, 45),
]

# Daftar jasa kirim (nama, ongkos kirim)
DAFTAR_JASA_KIRIM = [
    ("JNE Reguler", 15000),
    ("J&T Express", 14000),
    ("SiCepat", 13000),
    ("Pos Indonesia", 12000),
]


# ==========================================
# 1. MANAJEMEN PENYIMPANAN LOKAL (JSON)
# ==========================================
def muat_data():
    """Memuat data dari file JSON lokal. Jika belum ada, buat struktur awal dinamis."""
    if not os.path.exists(DATA_FILE):
        data_awal = {
            "users": [
                {
                    "username": "admin",
                    "password": "123",
                    "nama": "Administrator Utama",
                    "role": "admin"
                },
                {
                    "username": "user",
                    "password": "123",
                    "nama": "Pelanggan Pertama",
                    "role": "user"
                }
            ],
            "kategori": ["Atasan", "Dress", "Aksesoris"],
            "produk": [
                {
                    "kode": "PRD-001",
                    "nama": "Kemeja Flanel Kasual",
                    "kategori": "Atasan",
                    "harga": 185000,
                    "stok": 50
                },
                {
                    "kode": "PRD-002",
                    "nama": "Dress Midi Floral",
                    "kategori": "Dress",
                    "harga": 275000,
                    "stok": 40
                },
                {
                    "kode": "PRD-003",
                    "nama": "Tas Selempang Wanita",
                    "kategori": "Aksesoris",
                    "harga": 225000,
                    "stok": 30
                }
            ],
            "transaksi": [],
            "keranjang": {},
            "versi_data": 2
        }
        simpan_data(data_awal)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    data.setdefault("keranjang", {})
    berubah_non_fashion = bersihkan_non_fashion(data)
    berubah_lama = perbarui_data_lama(data)
    if berubah_non_fashion or berubah_lama:
        simpan_data(data)
    return data


def simpan_data(data):
    """Menyimpan seluruh perubahan data ke file JSON lokal."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def bersihkan_non_fashion(data):
    """Menghapus produk & kategori non-fashion (mis. elektronik) dari data lama."""
    berubah = False
    for p in list(data["produk"]):
        if (p["kategori"].lower() in KATEGORI_NON_FASHION
                or p["nama"].lower() in NAMA_NON_FASHION):
            hapus_produk_dari_data(data, p)
            berubah = True
    kategori_baru = [k for k in data["kategori"] if k.lower() not in KATEGORI_NON_FASHION]
    if len(kategori_baru) != len(data["kategori"]):
        data["kategori"] = kategori_baru
        berubah = True
    return berubah


def perbarui_data_lama(data):
    """
    Menyesuaikan data lama:
    - Kategori produk bawaan dibetulkan (kemeja = Atasan, dress = Dress, tas = Aksesoris).
    - Stok produk bawaan ditambah satu kali saja (ditandai dengan versi_data).
    """
    berubah = False

    for p in data["produk"]:
        benar = KATEGORI_PRODUK_BENAR.get(p["nama"].lower())
        if benar and p["kategori"] != benar:
            p["kategori"] = benar
            berubah = True
        if benar and not any(k.lower() == benar.lower() for k in data["kategori"]):
            data["kategori"].append(benar)
            berubah = True

    # Samakan kategori di riwayat transaksi agar laporan per kategori ikut benar
    for t in data["transaksi"]:
        benar = KATEGORI_PRODUK_BENAR.get(t["nama_produk"].lower())
        if benar and t["kategori"] != benar:
            t["kategori"] = benar
            berubah = True

    # Kategori lama "Pakaian" dibuang jika sudah tidak dipakai produk mana pun
    if not any(p["kategori"].lower() == "pakaian" for p in data["produk"]):
        kategori_baru = [k for k in data["kategori"] if k.lower() != "pakaian"]
        if len(kategori_baru) != len(data["kategori"]):
            data["kategori"] = kategori_baru
            berubah = True

    # Penambahan stok satu kali (stok yang sudah lebih besar tidak diturunkan)
    if data.get("versi_data", 1) < 2:
        for p in data["produk"]:
            target = STOK_BAWAAN.get(p["nama"].lower())
            if target and p["stok"] < target:
                p["stok"] = target
        data["versi_data"] = 2
        berubah = True

    # Penambahan produk fashion (Atasan, Bawahan, Aksesoris) satu kali saja
    if data.get("versi_data", 1) < 3:
        for nama, kategori, harga, stok in PRODUK_TAMBAHAN:
            if any(p["nama"].lower() == nama.lower() for p in data["produk"]):
                continue
            if not any(k.lower() == kategori.lower() for k in data["kategori"]):
                data["kategori"].append(kategori)
            data["produk"].append({
                "kode": generate_kode_produk(data["produk"]),
                "nama": nama,
                "kategori": kategori,
                "harga": harga,
                "stok": stok
            })
        data["versi_data"] = 3
        berubah = True

    return berubah


def susun_ulang_kode(data):
    """Merapikan kode produk agar berurutan lagi (PRD-001, PRD-002, ...) setelah ada yang dihapus."""
    pemetaan = {}
    for i, p in enumerate(data["produk"], start=1):
        kode_baru = f"PRD-{i:03d}"
        if p["kode"] != kode_baru:
            pemetaan[p["kode"]] = kode_baru
            p["kode"] = kode_baru

    if not pemetaan:
        return
    for t in data["transaksi"]:
        if t["kode_produk"] in pemetaan:
            t["kode_produk"] = pemetaan[t["kode_produk"]]
    for isi in data.get("keranjang", {}).values():
        for item in isi:
            if item["kode"] in pemetaan:
                item["kode"] = pemetaan[item["kode"]]


def hapus_produk_dari_data(data, produk):
    """Hapus produk, lalu susun ulang nomor/kode produk supaya urutan kembali dari 1."""
    kode_lama = produk["kode"]
    # Riwayat transaksi produk yang dihapus ditandai agar tidak bentrok dengan kode baru
    for t in data["transaksi"]:
        if t["kode_produk"] == kode_lama:
            t["kode_produk"] = f"{kode_lama} (dihapus)"
    # Keluarkan produk ini dari semua keranjang
    for isi in data.get("keranjang", {}).values():
        isi[:] = [item for item in isi if item["kode"] != kode_lama]
    data["produk"].remove(produk)
    susun_ulang_kode(data)


# ==========================================
# 2. UTILITAS VALIDASI INPUT & TAMPILAN
# ==========================================
def garis(panjang=60):
    print("=" * panjang)


def sub_garis(panjang=60):
    print("-" * panjang)


HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
LEBAR = 62


def tanggal_jam():
    """Contoh hasil: 'Kamis, 26-11-2026 | 15:50:06'."""
    n = datetime.now()
    return f"{HARI[n.weekday()]}, {n.day:02d}-{n.month:02d}-{n.year} | {n.strftime('%H:%M:%S')}"


def tampilkan_banner():
    """Banner sambutan (ditampilkan sekali saat program dibuka)."""
    print("=" * LEBAR)
    print("SELAMAT DATANG DI".center(LEBAR))
    print("SERLUNE FASHION STORE".center(LEBAR))
    print("Fashion Wanita - Belanja Praktis dan Nyaman".center(LEBAR))
    print(tanggal_jam().center(LEBAR))
    print("=" * LEBAR)


def tampilkan_header(judul):
    """Header menu: ========== JUDUL | Hari, tanggal | jam =========="""
    print(f" {judul} | {tanggal_jam()} ".center(LEBAR, "="))


def format_rupiah(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")


def input_pilihan(min_angka, max_angka, teks_prompt="Pilih menu"):
    """
    Memastikan pengguna hanya bisa memilih angka dalam rentang [min_angka..max_angka].
    Menolak angka di luar rentang atau input non-angka tanpa error.
    """
    while True:
        pilihan = input(f"{teks_prompt}: ").strip()
        if pilihan.isdigit():
            angka = int(pilihan)
            if min_angka <= angka <= max_angka:
                return angka
        print(f"[!] Input tidak valid! Masukkan angka antara {min_angka} sampai {max_angka}.")


def input_angka_positif(teks_prompt, min_val=1):
    """Memastikan input berupa bilangan bulat >= min_val."""
    while True:
        nilai = input(teks_prompt).strip()
        if nilai.isdigit() and int(nilai) >= min_val:
            return int(nilai)
        print(f"[!] Input tidak valid! Masukkan angka bulat minimal {min_val}.")


def input_teks_wajib(teks_prompt):
    """Memastikan input teks tidak kosong."""
    while True:
        teks = input(teks_prompt).strip()
        if teks:
            return teks
        print("[!] Input tidak boleh kosong!")


def generate_kode_produk(produk_list):
    """Membuat kode produk otomatis berurutan (PRD-001, PRD-002, dst.)."""
    if not produk_list:
        return "PRD-001"
    nomor_terakhir = 0
    for p in produk_list:
        kode = p.get("kode", "")
        if kode.startswith("PRD-"):
            bagian_angka = kode.replace("PRD-", "")
            if bagian_angka.isdigit():
                nomor_terakhir = max(nomor_terakhir, int(bagian_angka))
    return f"PRD-{nomor_terakhir + 1:03d}"


def generate_id_transaksi(transaksi_list):
    """Membuat ID transaksi otomatis berurutan (TRX-0001, dst.)."""
    return f"TRX-{len(transaksi_list) + 1:04d}"


# ==========================================
# 3. AUTENTIKASI (LOGIN & REGISTRASI)
# ==========================================
def proses_registrasi(data):
    print()
    tampilkan_header("REGISTRASI USER")

    while True:
        username = input("Username baru (atau 0 untuk kembali): ").strip()
        if username == "0":
            return
        if not username:
            print("[!] Username tidak boleh kosong.")
            continue
        if any(u["username"].lower() == username.lower() for u in data["users"]):
            print("[!] Username sudah digunakan! Silakan pilih username lain.")
            continue
        break

    password = input_teks_wajib("Password: ")
    nama = input_teks_wajib("Nama Lengkap: ")

    data["users"].append({
        "username": username,
        "password": password,
        "nama": nama,
        "role": "user"
    })
    simpan_data(data)
    print(f"\n[v] Registrasi berhasil! Silakan login sebagai User, {nama}.")


def proses_login(data):
    """Satu pintu login untuk Admin dan User. Peran ditentukan otomatis dari akun."""
    print()
    tampilkan_header("LOGIN")

    username = input("Username (atau 0 untuk kembali): ").strip()
    if username == "0":
        return None
    password = input("Password: ").strip()

    for user in data["users"]:
        if user["username"] == username and user["password"] == password:
            print(f"\n[v] Login berhasil! Selamat datang, {user['nama']} ({user['role'].upper()}).")
            return user

    print("\n[!] Login gagal! Username atau password salah.")
    return None


# ==========================================
# 4. FITUR USER (PEMBELI)
# ==========================================
def tampilkan_tabel_produk(daftar_produk, judul="DAFTAR PRODUK", admin=False):
    """
    Pembeli: ditampilkan dengan kolom No (urutan) supaya mudah memilih.
    Admin  : ditampilkan dengan kolom Kode seperti sebelumnya.
    """
    sub_garis(75)
    print(f"{judul}")
    sub_garis(75)
    if not daftar_produk:
        print("Tidak ada produk yang sesuai untuk ditampilkan.")
        sub_garis(75)
        return
    if admin:
        print(f"{'Kode':<10} | {'Nama Produk':<25} | {'Kategori':<14} | {'Harga':<15} | {'Stok':<5}")
        sub_garis(75)
        for p in daftar_produk:
            print(f"{p['kode']:<10} | {p['nama']:<25} | {p['kategori']:<14} | {format_rupiah(p['harga']):<15} | {p['stok']:<5}")
    else:
        print(f"{'No':<4} | {'Nama Produk':<25} | {'Kategori':<14} | {'Harga':<15} | {'Stok':<5}")
        sub_garis(75)
        for no, p in enumerate(daftar_produk, start=1):
            print(f"{no:<4} | {p['nama']:<25} | {p['kategori']:<14} | {format_rupiah(p['harga']):<15} | {p['stok']:<5}")
    sub_garis(75)


def pilih_produk(produk_sumber):
    """
    Pembeli memilih produk dengan NOMOR urut atau NAMA produk (tidak perlu kode).
    Mengembalikan produk yang dipilih, atau None jika batal / tidak ditemukan.
    """
    masukan = input("Masukkan Nomor atau Nama Produk (atau 0 untuk kembali): ").strip()
    if masukan == "0" or not masukan:
        return None

    if masukan.isdigit():
        no = int(masukan)
        if 1 <= no <= len(produk_sumber):
            return produk_sumber[no - 1]
        print(f"[!] Nomor produk '{masukan}' tidak ada dalam daftar.")
        return None

    kata = masukan.lower()
    cocok_persis = [p for p in produk_sumber if p["nama"].lower() == kata]
    if cocok_persis:
        return cocok_persis[0]

    cocok = [p for p in produk_sumber if kata in p["nama"].lower()]
    if not cocok:
        print(f"[!] Produk dengan nama '{masukan}' tidak ditemukan.")
        return None
    if len(cocok) == 1:
        return cocok[0]

    print("\nBeberapa produk cocok dengan nama tersebut:")
    for i, p in enumerate(cocok, start=1):
        print(f"{i}. {p['nama']} - {format_rupiah(p['harga'])}")
    print("0. Batal")
    pilih = input_pilihan(0, len(cocok), "Pilih produk")
    if pilih == 0:
        return None
    return cocok[pilih - 1]


def pilih_metode_pembayaran():
    """Menampilkan pilihan pembayaran. Mengembalikan teks detail pembayaran, atau None jika batal."""
    sub_garis()
    print("PILIH METODE PEMBAYARAN")
    print("1. Kartu Kredit (Visa / Mastercard / JCB - Bayar Penuh)")
    print("2. Transfer Bank (Virtual Account BCA / BRI / Mandiri)")
    print("3. E-Wallet / QRIS (GoPay / OVO / DANA)")
    print("4. Batal & Kembali ke Menu Sebelumnya")
    pilih_bayar = input_pilihan(1, 4, "Pilih metode pembayaran")

    if pilih_bayar == 4:
        print("[i] Transaksi dibatalkan.")
        return None

    if pilih_bayar == 1:
        print("\n--- Detail Pembayaran Kartu Kredit ---")
        while True:
            no_kartu = input("Nomor Kartu Kredit (16 digit, atau 0 untuk batal): ").strip()
            if no_kartu == "0":
                return None
            if no_kartu.isdigit() and len(no_kartu) == 16:
                break
            print("[!] Nomor kartu kredit harus terdiri dari tepat 16 digit angka.")
        nama_pemilik = input_teks_wajib("Nama Pemilik Kartu: ")
        kartu_masked = f"****-****-****-{no_kartu[-4:]}"
        return f"Kartu Kredit ({kartu_masked} - a.n. {nama_pemilik})"

    if pilih_bayar == 2:
        print("\n--- Detail Transfer Bank (Virtual Account) ---")
        print("1. VA BCA")
        print("2. VA BRI")
        print("3. VA Mandiri")
        print("4. Batal & Kembali")
        bank_pilih = input_pilihan(1, 4, "Pilih Bank")
        if bank_pilih == 4:
            return None
        nama_bank = {1: "VA BCA", 2: "VA BRI", 3: "VA Mandiri"}[bank_pilih]
        return f"Transfer Bank ({nama_bank})"

    print("\n--- Detail E-Wallet / QRIS ---")
    print("1. GoPay")
    print("2. OVO")
    print("3. DANA")
    print("4. Batal & Kembali")
    ew_pilih = input_pilihan(1, 4, "Pilih E-Wallet")
    if ew_pilih == 4:
        return None
    nama_ew = {1: "GoPay", 2: "OVO", 3: "DANA"}[ew_pilih]
    return f"E-Wallet / QRIS ({nama_ew})"


def pilih_jasa_kirim():
    """Menampilkan pilihan jasa kirim. Mengembalikan (nama, ongkir), atau None jika batal."""
    sub_garis()
    print("PILIH JASA KIRIM")
    for i, (nama, ongkir) in enumerate(DAFTAR_JASA_KIRIM, start=1):
        print(f"{i}. {nama} - {format_rupiah(ongkir)}")
    idx_batal = len(DAFTAR_JASA_KIRIM) + 1
    print(f"{idx_batal}. Batal & Kembali ke Menu Sebelumnya")
    pilih = input_pilihan(1, idx_batal, "Pilih jasa kirim")
    if pilih == idx_batal:
        print("[i] Transaksi dibatalkan.")
        return None
    return DAFTAR_JASA_KIRIM[pilih - 1]


def buat_transaksi(data, current_user, produk, qty, detail_pembayaran, waktu,
                   jasa_kirim="-", ongkir=0):
    """Mengurangi stok & mencatat satu transaksi (tanggal + jam lengkap)."""
    produk["stok"] -= qty
    tanggal_str = waktu.strftime("%Y-%m-%d")
    jam_str = waktu.strftime("%H:%M:%S")

    transaksi_baru = {
        "id_transaksi": generate_id_transaksi(data["transaksi"]),
        "username": current_user["username"],
        "nama_pembeli": current_user["nama"],
        "kode_produk": produk["kode"],
        "nama_produk": produk["nama"],
        "kategori": produk["kategori"],
        "harga_satuan": produk["harga"],
        "jumlah": qty,
        "total_harga": produk["harga"] * qty,
        "jasa_kirim": jasa_kirim,
        "ongkir": ongkir,
        "metode_pembayaran": detail_pembayaran,
        "tanggal": tanggal_str,
        "jam": jam_str,
        "waktu_lengkap": f"{tanggal_str} {jam_str} WIB"
    }
    data["transaksi"].append(transaksi_baru)
    return transaksi_baru


def get_keranjang(data, username):
    """Mengambil keranjang milik user (item produk yang sudah dihapus otomatis dibuang)."""
    keranjang = data.setdefault("keranjang", {}).setdefault(username, [])
    keranjang[:] = [item for item in keranjang
                    if any(p["kode"] == item["kode"] for p in data["produk"])]
    return keranjang


def cari_produk_by_kode(data, kode):
    return next((p for p in data["produk"] if p["kode"] == kode), None)


def tambah_ke_keranjang(data, current_user, produk, qty):
    keranjang = get_keranjang(data, current_user["username"])
    item = next((i for i in keranjang if i["kode"] == produk["kode"]), None)
    if item:
        item["jumlah"] += qty
    else:
        keranjang.append({"kode": produk["kode"], "jumlah": qty})
    simpan_data(data)
    print(f"\n[v] '{produk['nama']}' ({qty} unit) berhasil dimasukkan ke keranjang.")


def proses_beli_produk(data, current_user, daftar_referensi=None):
    """
    Alur pembelian produk:
    - Pilih produk dengan nomor atau nama.
    - Pilih: Beli Sekarang atau Masukkan ke Keranjang.
    - Pilih jasa kirim, lalu metode pembayaran.
    - Tanpa voucher, tanpa cicilan, tanpa tenor kredit, tanpa pembayaran cash.
    - Mencatat tanggal dan waktu lengkap (jam:menit:detik) saat pembelian.
    """
    produk_sumber = daftar_referensi if daftar_referensi is not None else data["produk"]
    if not produk_sumber:
        print("[!] Tidak ada produk yang tersedia untuk dibeli.")
        return

    tampilkan_tabel_produk(produk_sumber, "PILIH PRODUK")

    produk_dipilih = pilih_produk(produk_sumber)
    if not produk_dipilih:
        return

    if produk_dipilih["stok"] <= 0:
        print(f"[!] Maaf, stok untuk '{produk_dipilih['nama']}' sedang habis.")
        return

    print(f"\nProduk dipilih : {produk_dipilih['nama']}")
    print(f"Harga satuan   : {format_rupiah(produk_dipilih['harga'])}")
    print(f"Stok tersedia  : {produk_dipilih['stok']} unit")

    print("\n1. Beli Sekarang")
    print("2. Masukkan ke Keranjang")
    print("3. Batal & Kembali")
    aksi = input_pilihan(1, 3, "Pilih tindakan")
    if aksi == 3:
        return

    # Batas jumlah: untuk keranjang, hitung yang sudah ada di keranjang
    batas = produk_dipilih["stok"]
    if aksi == 2:
        keranjang = get_keranjang(data, current_user["username"])
        sudah = next((i["jumlah"] for i in keranjang if i["kode"] == produk_dipilih["kode"]), 0)
        batas = produk_dipilih["stok"] - sudah
        if batas <= 0:
            print(f"[!] Jumlah '{produk_dipilih['nama']}' di keranjang sudah mencapai stok maksimal.")
            return

    while True:
        qty_str = input(f"Masukkan jumlah (1-{batas}, atau 0 untuk batal): ").strip()
        if qty_str == "0":
            print("[i] Dibatalkan.")
            return
        if qty_str.isdigit():
            qty = int(qty_str)
            if 1 <= qty <= batas:
                break
        print(f"[!] Jumlah tidak valid! Masukkan angka 1 sampai {batas} (atau 0 untuk batal).")

    if aksi == 2:
        tambah_ke_keranjang(data, current_user, produk_dipilih, qty)
        return

    total_produk = produk_dipilih["harga"] * qty

    jasa_kirim = pilih_jasa_kirim()
    if jasa_kirim is None:
        return
    nama_kirim, ongkir = jasa_kirim
    total_bayar = total_produk + ongkir

    detail_pembayaran = pilih_metode_pembayaran()
    if detail_pembayaran is None:
        return

    # Konfirmasi akhir
    sub_garis()
    print("KONFIRMASI PESANAN")
    print(f"Produk            : {produk_dipilih['nama']}")
    print(f"Jumlah            : {qty} unit")
    print(f"Subtotal Produk   : {format_rupiah(total_produk)}")
    print(f"Jasa Kirim        : {nama_kirim} ({format_rupiah(ongkir)})")
    print(f"Total Pembayaran  : {format_rupiah(total_bayar)}")
    print(f"Metode Pembayaran : {detail_pembayaran}")
    print("\n1. Konfirmasi & Bayar Sekarang")
    print("2. Batalkan Transaksi & Kembali")
    konf = input_pilihan(1, 2, "Konfirmasi")

    if konf == 2:
        print("[i] Transaksi dibatalkan.")
        return

    transaksi_baru = buat_transaksi(data, current_user, produk_dipilih, qty,
                                    detail_pembayaran, datetime.now(),
                                    nama_kirim, ongkir)
    simpan_data(data)

    garis()
    print("STRUK PEMBAYARAN BERHASIL")
    garis()
    print(f"ID Transaksi      : {transaksi_baru['id_transaksi']}")
    print(f"Tanggal & Waktu   : {transaksi_baru['waktu_lengkap']}")
    print(f"Pembeli           : {transaksi_baru['nama_pembeli']} (@{transaksi_baru['username']})")
    print(f"Produk            : {transaksi_baru['nama_produk']}")
    print(f"Jumlah            : {transaksi_baru['jumlah']} x {format_rupiah(transaksi_baru['harga_satuan'])}")
    print(f"Jasa Kirim        : {transaksi_baru['jasa_kirim']} ({format_rupiah(transaksi_baru['ongkir'])})")
    print(f"Total Dibayar     : {format_rupiah(transaksi_baru['total_harga'] + transaksi_baru['ongkir'])}")
    print(f"Metode Pembayaran : {transaksi_baru['metode_pembayaran']}")
    garis()


def menu_keranjang(data, current_user):
    """Keranjang belanja: lihat, ubah jumlah, hapus item, kosongkan, dan checkout."""
    while True:
        print()
        keranjang = get_keranjang(data, current_user["username"])
        garis(75)
        print("KERANJANG BELANJA SAYA")
        garis(75)

        if not keranjang:
            print("Keranjang Anda masih kosong.")
            sub_garis(75)
            print("1. Kembali")
            input_pilihan(1, 1, "Pilih opsi")
            return

        print(f"{'No':<4} | {'Nama Produk':<25} | {'Harga':<15} | {'Jml':<4} | {'Subtotal':<15}")
        sub_garis(75)
        total = 0
        for no, item in enumerate(keranjang, start=1):
            p = cari_produk_by_kode(data, item["kode"])
            subtotal = p["harga"] * item["jumlah"]
            total += subtotal
            print(f"{no:<4} | {p['nama']:<25} | {format_rupiah(p['harga']):<15} | {item['jumlah']:<4} | {format_rupiah(subtotal):<15}")
        sub_garis(75)
        print(f"Total Belanja : {format_rupiah(total)}")
        sub_garis(75)
        print("1. Ubah Jumlah Item")
        print("2. Hapus Item dari Keranjang")
        print("3. Checkout (Bayar Semua)")
        print("4. Kosongkan Keranjang")
        print("5. Kembali")

        pilih = input_pilihan(1, 5, "Pilih menu keranjang")

        if pilih == 5:
            return

        elif pilih == 1:
            no = input_pilihan(1, len(keranjang), "Nomor item yang diubah")
            item = keranjang[no - 1]
            p = cari_produk_by_kode(data, item["kode"])
            if p["stok"] <= 0:
                print(f"[!] Stok '{p['nama']}' sedang habis.")
                continue
            while True:
                baru = input(f"Jumlah baru (1-{p['stok']}, atau 0 untuk batal): ").strip()
                if baru == "0":
                    break
                if baru.isdigit() and 1 <= int(baru) <= p["stok"]:
                    item["jumlah"] = int(baru)
                    simpan_data(data)
                    print("[v] Jumlah item berhasil diubah.")
                    break
                print(f"[!] Jumlah tidak valid! Masukkan angka 1 sampai {p['stok']}.")

        elif pilih == 2:
            no = input_pilihan(1, len(keranjang), "Nomor item yang dihapus")
            item = keranjang.pop(no - 1)
            simpan_data(data)
            print("[v] Item berhasil dihapus dari keranjang.")

        elif pilih == 4:
            print("Yakin ingin mengosongkan keranjang?")
            print("1. Ya, Kosongkan")
            print("2. Batal")
            if input_pilihan(1, 2, "Konfirmasi") == 1:
                keranjang.clear()
                simpan_data(data)
                print("[v] Keranjang dikosongkan.")

        elif pilih == 3:
            # Cek stok semua item sebelum bayar
            bermasalah = False
            for item in keranjang:
                p = cari_produk_by_kode(data, item["kode"])
                if p["stok"] < item["jumlah"]:
                    print(f"[!] Stok '{p['nama']}' tersisa {p['stok']} unit. Ubah jumlah di keranjang dulu.")
                    bermasalah = True
            if bermasalah:
                continue

            jasa_kirim = pilih_jasa_kirim()
            if jasa_kirim is None:
                continue
            nama_kirim, ongkir = jasa_kirim

            detail_pembayaran = pilih_metode_pembayaran()
            if detail_pembayaran is None:
                continue

            sub_garis()
            print("KONFIRMASI CHECKOUT KERANJANG")
            for item in keranjang:
                p = cari_produk_by_kode(data, item["kode"])
                print(f"- {p['nama']} x {item['jumlah']} = {format_rupiah(p['harga'] * item['jumlah'])}")
            print(f"Subtotal Produk   : {format_rupiah(total)}")
            print(f"Jasa Kirim        : {nama_kirim} ({format_rupiah(ongkir)})")
            print(f"Total Pembayaran  : {format_rupiah(total + ongkir)}")
            print(f"Metode Pembayaran : {detail_pembayaran}")
            print("\n1. Konfirmasi & Bayar Sekarang")
            print("2. Batalkan & Kembali")
            if input_pilihan(1, 2, "Konfirmasi") == 2:
                print("[i] Checkout dibatalkan.")
                continue

            waktu = datetime.now()
            hasil = []
            for no_item, item in enumerate(keranjang):
                p = cari_produk_by_kode(data, item["kode"])
                # Ongkir hanya dihitung sekali per pesanan, pada item pertama
                ongkir_item = ongkir if no_item == 0 else 0
                hasil.append(buat_transaksi(data, current_user, p, item["jumlah"],
                                            detail_pembayaran, waktu,
                                            nama_kirim, ongkir_item))
            keranjang.clear()
            simpan_data(data)

            garis()
            print("STRUK PEMBAYARAN BERHASIL (CHECKOUT KERANJANG)")
            garis()
            print(f"Tanggal & Waktu   : {hasil[0]['waktu_lengkap']}")
            print(f"Pembeli           : {current_user['nama']} (@{current_user['username']})")
            sub_garis()
            for t in hasil:
                print(f"[{t['id_transaksi']}] {t['nama_produk']} : {t['jumlah']} x {format_rupiah(t['harga_satuan'])} = {format_rupiah(t['total_harga'])}")
            sub_garis()
            print(f"Jasa Kirim        : {nama_kirim} ({format_rupiah(ongkir)})")
            print(f"Total Dibayar     : {format_rupiah(sum(t['total_harga'] + t['ongkir'] for t in hasil))}")
            print(f"Metode Pembayaran : {detail_pembayaran}")
            garis()
            return


def menu_filter_produk(data, current_user, boleh_beli=True):
    """Filter produk: kategori, rentang harga, ready stok, urut harga."""
    sub_garis()
    print("FILTER PRODUK")
    print("1. Berdasarkan Kategori")
    print("2. Rentang Harga (Min - Max)")
    print("3. Hanya Produk Ready Stok")
    print("4. Urutkan Harga Termurah ke Termahal")
    print("5. Kembali")
    f_pilih = input_pilihan(1, 5, "Pilih filter")

    if f_pilih == 5:
        return

    if f_pilih == 1:
        if not data["kategori"]:
            print("[!] Belum ada kategori yang tersedia.")
            return
        for idx, kat in enumerate(data["kategori"], start=1):
            print(f"{idx}. {kat}")
        idx_kembali = len(data["kategori"]) + 1
        print(f"{idx_kembali}. Kembali")
        pilih_kat = input_pilihan(1, idx_kembali, "Pilih kategori")
        if pilih_kat == idx_kembali:
            return
        kat_terpilih = data["kategori"][pilih_kat - 1]
        hasil = [p for p in data["produk"] if p["kategori"].lower() == kat_terpilih.lower()]
        judul = f"KATEGORI: {kat_terpilih.upper()}"
    elif f_pilih == 2:
        harga_min = input_angka_positif("Harga minimum (Rp): ", min_val=0)
        harga_max = input_angka_positif("Harga maksimum (Rp): ", min_val=harga_min)
        hasil = [p for p in data["produk"] if harga_min <= p["harga"] <= harga_max]
        judul = f"HARGA {format_rupiah(harga_min)} - {format_rupiah(harga_max)}"
    elif f_pilih == 3:
        hasil = [p for p in data["produk"] if p["stok"] > 0]
        judul = "PRODUK READY STOK"
    else:
        hasil = sorted(data["produk"], key=lambda x: x["harga"])
        judul = "HARGA TERMURAH KE TERMAHAL"

    tampilkan_tabel_produk(hasil, judul)
    if boleh_beli:
        tawarkan_beli(data, current_user, hasil)


def menu_cari_produk(data, current_user, boleh_beli=True):
    """Cari produk berdasarkan nama atau kategori."""
    sub_garis()
    print("CARI PRODUK")
    kata_kunci = input("Kata kunci nama / kategori (atau 0 untuk kembali): ").strip().lower()
    if kata_kunci == "0" or not kata_kunci:
        return

    hasil = [
        p for p in data["produk"]
        if kata_kunci in p["nama"].lower()
        or kata_kunci in p["kategori"].lower()
    ]
    tampilkan_tabel_produk(hasil, f"HASIL PENCARIAN: '{kata_kunci}'")
    if boleh_beli:
        tawarkan_beli(data, current_user, hasil)


def tawarkan_beli(data, current_user, hasil):
    """Setelah filter/cari, tawarkan langsung beli / masukkan keranjang dari hasil yang tampil."""
    if not hasil:
        return
    print("1. Beli / Masukkan Keranjang dari Hasil Ini")
    print("2. Kembali")
    if input_pilihan(1, 2, "Pilih tindakan") == 1:
        proses_beli_produk(data, current_user, hasil)


def sub_menu_lihat_produk_saja(data, current_user):
    """Lihat produk tanpa membeli (hanya melihat, filter, dan cari)."""
    while True:
        print()
        tampilkan_tabel_produk(data["produk"], "DAFTAR PRODUK (HANYA LIHAT)")
        print("1. Filter Produk")
        print("2. Cari Produk")
        print("3. Kembali ke Menu Utama")

        pilih = input_pilihan(1, 3, "Pilih menu")

        if pilih == 1:
            menu_filter_produk(data, current_user, boleh_beli=False)
        elif pilih == 2:
            menu_cari_produk(data, current_user, boleh_beli=False)
        elif pilih == 3:
            return


def sub_menu_lihat_produk(data, current_user):
    """Belanja Produk (Filter / Cari / Beli / Keranjang)."""
    while True:
        print()
        tampilkan_tabel_produk(data["produk"], "DAFTAR PRODUK")
        print("1. Filter Produk")
        print("2. Cari Produk")
        print("3. Beli Produk / Masukkan ke Keranjang")
        print("4. Kembali ke Menu Utama")

        pilih = input_pilihan(1, 4, "Pilih menu")

        if pilih == 1:
            menu_filter_produk(data, current_user)
        elif pilih == 2:
            menu_cari_produk(data, current_user)
        elif pilih == 3:
            proses_beli_produk(data, current_user)
        elif pilih == 4:
            return


def lihat_riwayat_transaksi_user(data, current_user):
    garis(75)
    print(f"RIWAYAT PEMBELIAN - {current_user['nama'].upper()}")
    garis(75)
    milik_user = [t for t in data["transaksi"] if t["username"] == current_user["username"]]

    if not milik_user:
        print("Anda belum memiliki riwayat transaksi pembelian.")
    else:
        for t in milik_user:
            print(f"ID Transaksi   : {t['id_transaksi']}")
            print(f"Tanggal & Jam  : {t['waktu_lengkap']}")
            print(f"Produk         : {t['nama_produk']} - {t['jumlah']} unit")
            print(f"Jasa Kirim     : {t.get('jasa_kirim', '-')} ({format_rupiah(t.get('ongkir', 0))})")
            print(f"Total Bayar    : {format_rupiah(t['total_harga'] + t.get('ongkir', 0))}")
            print(f"Pembayaran     : {t['metode_pembayaran']}")
            sub_garis(75)

    print("1. Kembali ke Menu Utama User")
    pilih = input_pilihan(1, 1, "Pilih opsi")
    if pilih == 1:
        return


def menu_utama_user(data, current_user):
    """Menu Utama khusus User."""
    while True:
        print()
        tampilkan_header("MENU PEMBELI")
        print(f"Halo, {current_user['nama']}!")
        print("1. Lihat Produk (Tanpa Membeli)")
        print("2. Belanja Produk (Filter / Cari / Beli)")
        print("3. Keranjang Saya")
        print("4. Riwayat Transaksi Saya")
        print("5. Logout")
        print("6. Keluar dari Program")

        pilih = input_pilihan(1, 6, "Pilih menu")

        if pilih == 1:
            sub_menu_lihat_produk_saja(data, current_user)
        elif pilih == 2:
            sub_menu_lihat_produk(data, current_user)
        elif pilih == 3:
            menu_keranjang(data, current_user)
        elif pilih == 4:
            lihat_riwayat_transaksi_user(data, current_user)
        elif pilih == 5:
            print("[i] Anda telah logout.")
            return "logout"
        elif pilih == 6:
            return "keluar"


# ==========================================
# 5. FITUR ADMIN (PENGELOLA TOKO)
# ==========================================
def admin_tambah_produk(data):
    garis()
    print("TAMBAH PRODUK BARU")
    sub_garis()

    nama = input("Masukkan Nama Produk (atau 0 untuk kembali): ").strip()
    if nama == "0":
        return
    if not nama:
        print("[!] Nama produk tidak boleh kosong.")
        return

    # Pilih kategori dinamis
    if not data["kategori"]:
        print("[!] Belum ada kategori. Membuat kategori default 'Umum'.")
        data["kategori"].append("Umum")

    print("\nPilih Kategori Produk:")
    for idx, kat in enumerate(data["kategori"], start=1):
        print(f"{idx}. {kat}")
    idx_baru = len(data["kategori"]) + 1
    idx_batal = len(data["kategori"]) + 2
    print(f"{idx_baru}. + Buat Kategori Baru Langsung")
    print(f"{idx_batal}. Batal & Kembali")

    pilih_kat = input_pilihan(1, idx_batal, "Pilih kategori")
    if pilih_kat == idx_batal:
        return
    elif pilih_kat == idx_baru:
        kat_baru = input_teks_wajib("Masukkan nama kategori baru: ")
        if not any(k.lower() == kat_baru.lower() for k in data["kategori"]):
            data["kategori"].append(kat_baru)
        kategori_terpilih = kat_baru
    else:
        kategori_terpilih = data["kategori"][pilih_kat - 1]

    harga = input_angka_positif("Masukkan Harga Produk (Rp): ", min_val=100)
    stok = input_angka_positif("Masukkan Stok Awal Produk: ", min_val=0)

    kode_otomatis = generate_kode_produk(data["produk"])
    produk_baru = {
        "kode": kode_otomatis,
        "nama": nama,
        "kategori": kategori_terpilih,
        "harga": harga,
        "stok": stok
    }

    data["produk"].append(produk_baru)
    simpan_data(data)
    print(f"\n[v] Produk berhasil ditambahkan dengan Kode Otomatis: {kode_otomatis}")


def admin_edit_produk(data):
    garis(75)
    print("EDIT DATA & HARGA PRODUK")
    tampilkan_tabel_produk(data["produk"], "PILIH PRODUK UNTUK DIEDIT", admin=True)

    kode = input("Masukkan Kode Produk (atau 0 untuk kembali): ").strip().upper()
    if kode == "0":
        return

    produk = next((p for p in data["produk"] if p["kode"].upper() == kode), None)
    if not produk:
        print(f"[!] Kode produk '{kode}' tidak ditemukan.")
        return

    print(f"\nMengedit Produk: {produk['kode']} - {produk['nama']}")
    print("1. Ubah Nama Produk")
    print("2. Ubah Kategori Produk")
    print("3. Ubah Harga Produk")
    print("4. Ubah Jumlah Stok")
    print("5. Kembali ke Menu Admin")

    pilih = input_pilihan(1, 5, "Pilih bagian yang diubah")
    if pilih == 5:
        return
    elif pilih == 1:
        produk["nama"] = input_teks_wajib("Masukkan Nama Produk Baru: ")
    elif pilih == 2:
        for idx, kat in enumerate(data["kategori"], start=1):
            print(f"{idx}. {kat}")
        p_kat = input_pilihan(1, len(data["kategori"]), "Pilih kategori baru")
        produk["kategori"] = data["kategori"][p_kat - 1]
    elif pilih == 3:
        produk["harga"] = input_angka_positif("Masukkan Harga Baru (Rp): ", min_val=100)
    elif pilih == 4:
        produk["stok"] = input_angka_positif("Masukkan Jumlah Stok Baru: ", min_val=0)

    simpan_data(data)
    print(f"[v] Data produk {produk['kode']} berhasil diperbarui!")


def admin_hapus_produk(data):
    garis(75)
    print("HAPUS PRODUK")
    tampilkan_tabel_produk(data["produk"], "PILIH PRODUK UNTUK DIHAPUS", admin=True)

    kode = input("Masukkan Kode Produk (atau 0 untuk kembali): ").strip().upper()
    if kode == "0":
        return

    produk = next((p for p in data["produk"] if p["kode"].upper() == kode), None)
    if not produk:
        print(f"[!] Kode produk '{kode}' tidak ditemukan.")
        return

    print(f"Yakin ingin menghapus '{produk['nama']}' ({produk['kode']})?")
    print("1. Ya, Hapus Permanen")
    print("2. Batal & Kembali")
    konf = input_pilihan(1, 2, "Konfirmasi hapus")
    if konf == 1:
        kode_dihapus = produk["kode"]
        # Hapus lalu susun ulang urutan: produk nomor 2 menjadi nomor 1, dst.
        hapus_produk_dari_data(data, produk)
        simpan_data(data)
        print(f"[v] Produk {kode_dihapus} berhasil dihapus. Urutan produk sudah dirapikan kembali.")


def admin_restock_cepat(data):
    garis(75)
    print("RESTOCK / TAMBAH STOK PRODUK")
    tampilkan_tabel_produk(data["produk"], "DAFTAR STOK PRODUK SAAT INI", admin=True)

    kode = input("Masukkan Kode Produk (atau 0 untuk kembali): ").strip().upper()
    if kode == "0":
        return

    produk = next((p for p in data["produk"] if p["kode"].upper() == kode), None)
    if not produk:
        print(f"[!] Kode produk '{kode}' tidak ditemukan.")
        return

    tambahan = input_angka_positif(f"Masukkan jumlah stok masuk untuk '{produk['nama']}': ", min_val=1)
    produk["stok"] += tambahan
    simpan_data(data)
    print(f"[v] Stok '{produk['nama']}' berhasil ditambah menjadi {produk['stok']} unit.")


def admin_kelola_kategori(data):
    while True:
        garis()
        print("MANAJEMEN KATEGORI PRODUK")
        print("Kategori Terdaftar:")
        for idx, kat in enumerate(data["kategori"], start=1):
            jumlah_item = sum(1 for p in data["produk"] if p["kategori"].lower() == kat.lower())
            print(f"  {idx}. {kat} ({jumlah_item} produk)")
        sub_garis()
        print("1. Tambah Kategori Baru")
        print("2. Hapus Kategori")
        print("3. Kembali ke Menu Utama Admin")

        pilih = input_pilihan(1, 3, "Pilih menu kategori")
        if pilih == 3:
            return
        elif pilih == 1:
            nama_kat = input_teks_wajib("Masukkan nama kategori baru: ")
            if any(k.lower() == nama_kat.lower() for k in data["kategori"]):
                print("[!] Kategori tersebut sudah ada.")
            else:
                data["kategori"].append(nama_kat)
                simpan_data(data)
                print(f"[v] Kategori '{nama_kat}' berhasil ditambahkan.")
        elif pilih == 2:
            if not data["kategori"]:
                print("[!] Tidak ada kategori untuk dihapus.")
                continue
            idx_hapus = input_pilihan(1, len(data["kategori"]), "Pilih nomor kategori yang dihapus")
            kat_target = data["kategori"][idx_hapus - 1]
            dipakai = any(p["kategori"].lower() == kat_target.lower() for p in data["produk"])
            if dipakai:
                print(f"[!] Kategori '{kat_target}' masih digunakan oleh produk aktif. Ubah kategori produk tersebut dulu.")
            else:
                data["kategori"].pop(idx_hapus - 1)
                simpan_data(data)
                print(f"[v] Kategori '{kat_target}' berhasil dihapus.")


def admin_laporan_penjualan(data):
    """
    Laporan penjualan terperinci:
    - Ringkasan KPI (Total Transaksi, Total Unit Terjual, Total Pendapatan, Produk Terlaris)
    - Rincian per transaksi lengkap dengan tanggal & jam (detik)
    - Filter laporan (Semua / Berdasarkan Tanggal / Berdasarkan Produk)
    """
    while True:
        garis(80)
        print("LAPORAN PENJUALAN TOKO (DETAIL & ANALITIK)")
        garis(80)
        transaksi = data["transaksi"]

        if not transaksi:
            print("Belum ada data transaksi penjualan yang tercatat.")
            sub_garis(80)
            print("1. Kembali ke Menu Utama Admin")
            input_pilihan(1, 1, "Pilih opsi")
            return

        total_trx = len(transaksi)
        total_unit = sum(t["jumlah"] for t in transaksi)
        total_omzet = sum(t["total_harga"] for t in transaksi)

        # Hitung produk terlaris
        rekap_produk = {}
        for t in transaksi:
            key = f"{t['nama_produk']} ({t['kode_produk']})"
            rekap_produk[key] = rekap_produk.get(key, 0) + t["jumlah"]
        produk_terlaris = max(rekap_produk.items(), key=lambda x: x[1])

        print(f"Total Transaksi Berhasil : {total_trx} transaksi")
        print(f"Total Produk Terjual     : {total_unit} unit")
        print(f"Total Pendapatan (Omzet) : {format_rupiah(total_omzet)}")
        print(f"Produk Terlaris          : {produk_terlaris[0]} ({produk_terlaris[1]} unit)")
        sub_garis(80)
        print("Opsi Tampilan Laporan:")
        print("1. Tampilkan Semua Rincian Transaksi")
        print("2. Filter Laporan Berdasarkan Tanggal (YYYY-MM-DD)")
        print("3. Rekap Pendapatan per Kategori")
        print("4. Kembali ke Menu Utama Admin")

        pilih = input_pilihan(1, 4, "Pilih opsi laporan")
        if pilih == 4:
            return
        elif pilih == 1:
            sub_garis(80)
            print("RINCIAN SELURUH TRANSAKSI PENJUALAN")
            sub_garis(80)
            for t in transaksi:
                print(f"[{t['id_transaksi']}] Waktu: {t['waktu_lengkap']} | Pembeli: {t['nama_pembeli']} (@{t['username']})")
                print(f"   Item   : {t['nama_produk']} ({t['kode_produk']}) [{t['kategori']}] x {t['jumlah']} unit")
                print(f"   Kirim  : {t.get('jasa_kirim', '-')} ({format_rupiah(t.get('ongkir', 0))})")
                print(f"   Total  : {format_rupiah(t['total_harga'] + t.get('ongkir', 0))} | Metode: {t['metode_pembayaran']}")
                sub_garis(80)
        elif pilih == 2:
            tgl = input("Masukkan tanggal pencarian (format YYYY-MM-DD, contoh 2026-11-26): ").strip()
            hasil_tgl = [t for t in transaksi if t["tanggal"] == tgl]
            sub_garis(80)
            if not hasil_tgl:
                print(f"Tidak ditemukan transaksi pada tanggal {tgl}.")
            else:
                omzet_tgl = sum(t["total_harga"] for t in hasil_tgl)
                print(f"TRANSAKSI TANGGAL {tgl} | Total: {len(hasil_tgl)} trx | Omzet: {format_rupiah(omzet_tgl)}")
                sub_garis(80)
                for t in hasil_tgl:
                    print(f"[{t['id_transaksi']}] Jam: {t['jam']} WIB | {t['nama_produk']} ({t['jumlah']}x) = {format_rupiah(t['total_harga'])} ({t['metode_pembayaran']})")
            sub_garis(80)
        elif pilih == 3:
            rekap_kat = {}
            for t in transaksi:
                kat = t["kategori"]
                if kat not in rekap_kat:
                    rekap_kat[kat] = {"unit": 0, "omzet": 0}
                rekap_kat[kat]["unit"] += t["jumlah"]
                rekap_kat[kat]["omzet"] += t["total_harga"]
            sub_garis(80)
            print("REKAP PENJUALAN PER KATEGORI")
            sub_garis(80)
            for kat, info in rekap_kat.items():
                print(f"- {kat:<18} : {info['unit']} unit terjual | Pendapatan: {format_rupiah(info['omzet'])}")
            sub_garis(80)


def admin_kelola_pengguna(data, current_user):
    garis(75)
    print("DAFTAR PENGGUNA TERDAFTAR")
    garis(75)
    print(f"{'No':<4} | {'Username':<18} | {'Nama Lengkap':<25} | {'Role':<10}")
    sub_garis(75)
    for idx, u in enumerate(data["users"], start=1):
        print(f"{idx:<4} | {u['username']:<18} | {u['nama']:<25} | {u['role'].upper():<10}")
    sub_garis(75)
    print("1. Hapus Akun Pengguna")
    print("2. Kembali ke Menu Utama Admin")

    pilih = input_pilihan(1, 2, "Pilih opsi")
    if pilih == 2:
        return

    idx_user = input_pilihan(1, len(data["users"]), "Pilih nomor pengguna yang akan dihapus")
    target = data["users"][idx_user - 1]
    if target["username"] == current_user["username"]:
        print("[!] Anda tidak dapat menghapus akun Anda sendiri yang sedang login.")
        return

    # Akun Administrator Utama dilindungi agar toko selalu punya admin
    if target["username"] == "admin":
        print("[!] Akun Administrator Utama tidak boleh dihapus.")
        return

    data["users"].pop(idx_user - 1)
    simpan_data(data)
    print(f"[v] Akun '{target['username']}' berhasil dihapus.")


def admin_tambah_akun_admin(data, current_user):
    """
    Menambahkan akun Admin baru dengan alur yang aman dan logis:
    1. Admin yang sedang login memasukkan password-nya dulu (verifikasi).
    2. Username unik dan tanpa spasi.
    3. Password minimal 3 karakter dan diketik dua kali (konfirmasi).
    4. Ada konfirmasi akhir sebelum akun dibuat.
    """
    garis()
    print("TAMBAH AKUN ADMIN BARU")
    sub_garis()

    # 1. Verifikasi admin yang sedang login (maksimal 3 percobaan)
    for percobaan in range(3):
        pw_sekarang = input("Masukkan password Anda untuk verifikasi (atau 0 untuk kembali): ").strip()
        if pw_sekarang == "0":
            return
        if pw_sekarang == current_user["password"]:
            break
        print(f"[!] Password salah. Sisa percobaan: {2 - percobaan}")
    else:
        print("[!] Verifikasi gagal. Kembali ke menu admin.")
        return

    # 2. Username
    while True:
        username = input("Username admin baru (atau 0 untuk kembali): ").strip()
        if username == "0":
            return
        if not username:
            print("[!] Username tidak boleh kosong.")
            continue
        if " " in username:
            print("[!] Username tidak boleh mengandung spasi.")
            continue
        if any(u["username"].lower() == username.lower() for u in data["users"]):
            print("[!] Username sudah digunakan! Silakan pilih username lain.")
            continue
        break

    # 3. Password + konfirmasi
    while True:
        password = input_teks_wajib("Password (minimal 3 karakter): ")
        if len(password) < 3:
            print("[!] Password terlalu pendek, minimal 3 karakter.")
            continue
        ulang = input("Ketik ulang password: ").strip()
        if ulang != password:
            print("[!] Password tidak sama. Silakan ulangi.")
            continue
        break

    nama = input_teks_wajib("Nama Lengkap: ")

    # 4. Konfirmasi akhir
    sub_garis()
    print("KONFIRMASI AKUN ADMIN BARU")
    print(f"Username     : {username}")
    print(f"Nama Lengkap : {nama}")
    print("Role         : ADMIN")
    print("\n1. Buat Akun Admin")
    print("2. Batal & Kembali")
    if input_pilihan(1, 2, "Konfirmasi") == 2:
        print("[i] Pembuatan akun admin dibatalkan.")
        return

    data["users"].append({
        "username": username,
        "password": password,
        "nama": nama,
        "role": "admin"
    })
    simpan_data(data)
    print(f"\n[v] Akun Admin '{username}' atas nama {nama} berhasil dibuat.")


def menu_utama_admin(data, current_user):
    """
    Menu Utama Admin yang dikembangkan lengkap (tanpa menu khusus 'Tampilkan Seluruh Produk').
    """
    while True:
        print()
        tampilkan_header("MENU ADMIN")
        print(f"Halo, {current_user['nama']}!")
        print("1. Tambah Produk Baru (Kode Produk Otomatis)")
        print("2. Edit Data & Harga Produk")
        print("3. Hapus Produk")
        print("4. Restock / Tambah Stok Produk")
        print("5. Manajemen Kategori Produk")
        print("6. Laporan Penjualan & Analitik Lengkap")
        print("7. Kelola Daftar Pengguna (User & Admin)")
        print("8. Tambah Akun Admin Baru")
        print("9. Logout (Kembali ke Menu Login) / Keluar")

        pilih = input_pilihan(1, 9, "Pilih menu Admin")

        if pilih == 1:
            admin_tambah_produk(data)
        elif pilih == 2:
            admin_edit_produk(data)
        elif pilih == 3:
            admin_hapus_produk(data)
        elif pilih == 4:
            admin_restock_cepat(data)
        elif pilih == 5:
            admin_kelola_kategori(data)
        elif pilih == 6:
            admin_laporan_penjualan(data)
        elif pilih == 7:
            admin_kelola_pengguna(data, current_user)
        elif pilih == 8:
            admin_tambah_akun_admin(data, current_user)
        elif pilih == 9:
            print("\n1. Logout (Kembali ke Menu Login)")
            print("2. Keluar Sepenuhnya dari Program")
            print("3. Batal & Tetap di Menu Admin")
            sub_pilih = input_pilihan(1, 3, "Pilih tindakan")
            if sub_pilih == 1:
                print("[i] Anda telah logout dari akun Admin.")
                return "logout"
            elif sub_pilih == 2:
                return "keluar"


# ==========================================
# 6. PROGRAM UTAMA
# ==========================================
data = muat_data()
tampilkan_banner()

while True:
    print()
    tampilkan_header("MENU AWAL")
    print("1. Login")
    print("2. Registrasi User")
    print("0. Keluar dari program")

    pilih_awal = input_pilihan(0, 2, "Pilih menu")

    if pilih_awal == 1:
        user_login = proses_login(data)
        if user_login:
            if user_login["role"] == "admin":
                hasil = menu_utama_admin(data, user_login)
            else:
                hasil = menu_utama_user(data, user_login)

            if hasil == "keluar":
                print("\nTerima kasih telah berbelanja di Serlune Fashion Store!")
                break

    elif pilih_awal == 2:
        proses_registrasi(data)

    elif pilih_awal == 0:
        print("\nTerima kasih telah berbelanja di Serlune Fashion Store!")
        break
