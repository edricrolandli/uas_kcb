# Desain Antarmuka: Aplikasi Analisis Sentimen Feedback Aslab IKLC

> Versi desain: 29 November 2026 · Pasangan dokumen: `project_plan.md` (bagian 9).
> Dokumen ini acuan saat membangun prototipe Streamlit. Setiap keputusan punya alasan satu baris; kalau saat membangun ada yang ingin diubah, ubah di sini dulu beserta alasannya.

**Design Read:** aplikasi kerja internal untuk ketua IKLC, dengan bahasa visual "meja kerja lab yang gelap dan tenang", dial **ENERGY 1 / RHYTHM 2 / MOTION 1**.

- ENERGY 1: alat yang dibaca lama untuk mencari kritik, bukan halaman pamer.
- RHYTHM 2: dua halaman dengan komposisi berbeda (halaman kerja dengan daftar panjang, dan halaman satu fokus untuk cek komentar).
- MOTION 1: hanya umpan balik bawaan (hover, fokus, indikator proses). Tidak ada animasi dekoratif.

---

## 1. Keputusan desain dan alasannya

| Keputusan | Pilihan | Alasan (satu baris) |
| --- | --- | --- |
| Karakter | Alat kerja tenang + satu ciri khas | Pengguna membaca ratusan komentar; tampilan harus mundur supaya teks praktikan yang maju |
| Tema | Gelap saja | Mengikuti identitas visual IKLC (keputusan pemilik). Kontras dinaikkan karena layar juga diproyeksikan |
| Ciri khas | Suara praktikan di depan | Inti aplikasi adalah membaca masukan praktikan, jadi kutipan komentar selalu jadi elemen paling menonjol di setiap halaman |
| Warna label | Negatif menonjol, Positif dan Netral redup | Tujuan pengguna menemukan kritik; satu-satunya warna kuat di layar diberikan ke Negatif |
| Font | Nunito | Terminal huruf membulat terasa ramah untuk "suara praktikan", jelas dibaca, dan bukan font bawaan Streamlit maupun pilihan default AI |
| Struktur | 2 halaman: Ringkasan semester, Cek komentar | Ringkasan untuk kerja tiap semester; Cek komentar untuk uji cepat dan tanya jawab dengan dosen |
| Layar awal | Ajakan unggah + tombol data contoh | Dosen bisa mencoba tanpa menyiapkan file; data contoh selalu diberi label "contoh" |
| Ringkasan | Satu baris angka, grafik per praktikum, daftar Negatif | Hanya tiga hal yang membantu keputusan "kritik mana yang perlu ditindaklanjuti" |
| Grafik | Bar horizontal 100% bertumpuk | Membandingkan proporsi antar-praktikum paling cepat, nama praktikum terbaca utuh |
| Daftar Negatif | Tabel + filter | Paling efisien untuk ratusan baris dan bisa diurutkan |
| Nama aslab | Saklar, bawaan tersembunyi | Aman saat demo, rekam video, dan layar diproyeksikan; ketua tetap bisa melihat nama asli |
| Keyakinan rendah | Tanda "perlu dibaca" + filter | Tetap di daftar utama supaya tidak ada komentar yang tersembunyi |
| Nada bahasa | Lugas, bahasa kerja lab | Pengguna orang lab; istilah praktikan, aslab, praktikum sudah akrab |

---

## 2. Token desain

### 2.1 Warna

Semua pasangan di bawah sudah dicek dengan pemeriksa kontras WCAG (rasio dihitung, bukan dikira-kira).

| Token | Nilai | Dipakai untuk |
| --- | --- | --- |
| `latar` | `#14161A` | Latar halaman |
| `permukaan` | `#1C1F24` | Area tabel, kotak input, panel hasil |
| `garis` | `#6B7280` | Batas input dan tombol sekunder (batas komponen wajib 3:1) |
| `teks` | `#ECEAE4` | Teks utama |
| `teks-redup` | `#A9AEB6` | Keterangan, label kecil, teks bantuan |
| `negatif` | `#E8735C` | Label, bar, dan penanda Negatif. **Satu-satunya warna kuat di layar** |
| `positif-teks` | `#86A898` | Tulisan "Positif" |
| `positif-bar` | `#5E7A6E` | Segmen Positif di grafik (sengaja redup) |
| `netral-bar` | `#6B7280` | Segmen Netral di grafik |
| `aksen-iklc` | `[WARNA RESMI IKLC]`, sementara `#7DB3E8` | Tombol utama, cincin fokus, tautan navigasi aktif |

Hasil pemeriksaan kontras:

| Pasangan | Rasio | Syarat | Hasil |
| --- | --- | --- | --- |
| `teks` di `latar` | 15,06:1 | 4,5:1 | Lolos |
| `teks` di `permukaan` | 13,74:1 | 4,5:1 | Lolos |
| `teks-redup` di `latar` | 8,12:1 | 4,5:1 | Lolos |
| `teks-redup` di `permukaan` | 7,41:1 | 4,5:1 | Lolos |
| `negatif` di `latar` | 6,07:1 | 4,5:1 | Lolos |
| `negatif` di `permukaan` | 5,54:1 | 4,5:1 | Lolos |
| `positif-teks` di `latar` | 6,96:1 | 4,5:1 | Lolos |
| `positif-bar` di `latar` | 3,87:1 | 3:1 (non-teks) | Lolos |
| `netral-bar` di `latar` | 3,75:1 | 3:1 (non-teks) | Lolos |
| `garis` di `permukaan` | 3,42:1 | 3:1 (non-teks) | Lolos |
| `aksen-iklc` sementara di `latar` | 8,18:1 | 3:1 cincin fokus, 4,5:1 teks | Lolos |
| `latar` (teks gelap) di tombol `aksen-iklc` sementara | 8,18:1 | 4,5:1 | Lolos |

Catatan penting:

- **Segmen grafik yang bersebelahan tidak cukup kontras satu sama lain** (mis. Negatif dengan Netral hanya 1,89:1). Karena itu setiap segmen dipisah celah 2 px berwarna `latar`, sehingga setiap segmen berbatasan dengan latar (semua ≥ 3:1). Persentase juga ditulis sebagai teks, jadi warna tidak pernah jadi satu-satunya penanda.
- Begitu warna resmi IKLC diketahui, **cek ulang kontrasnya** di `latar` dan sebagai latar tombol sebelum dipakai.
- Palet aktif: `aksen-iklc` sebagai warna identitas, tiga warna label sebagai warna data, sisanya netral. Tidak ada gradien, glow, atau bayangan besar.

### 2.2 Tipografi

| Peran | Ukuran | Tebal | Catatan |
| --- | --- | --- | --- |
| Judul halaman | 28 px | 700 | Satu per halaman |
| Judul bagian | 20 px | 700 | Kalimat biasa, bukan huruf kapital semua |
| Kutipan komentar (ciri khas) | 18 px | 600 | Dipakai di kutipan sorotan dan hasil cek komentar |
| Teks isi dan tabel | 16 px | 400 | Ukuran bawaan, jangan dikecilkan |
| Keterangan kecil | 14 px | 400 | Warna `teks-redup` |

- Font: **Nunito** (Google Fonts), berat 400, 600, 700.
- Cara memasang font tergantung versi Streamlit yang dipakai. Versi baru mendukung font kustom lewat `.streamlit/config.toml`; kalau tidak, pasang lewat CSS di `app.py` dengan `st.markdown(..., unsafe_allow_html=True)`. Ditulis langsung di kode sumber, bukan lewat skrip yang menambal file.
- Angka di tabel memakai angka tabular kalau font mendukung, supaya kolom keyakinan rata.

### 2.3 Bentuk, jarak, dan gerak

| Token | Nilai | Alasan |
| --- | --- | --- |
| Radius tombol dan input | 6 px | Cukup lembut, tetap terlihat sebagai kontrol |
| Radius panel | 8 px | Membedakan panel dari kontrol |
| Radius segmen grafik | 0 px | Batas segmen harus tegas untuk dibandingkan |
| Skala jarak | 8, 16, 24, 40, 64 px | Jarak besar (40 dan 64) memisahkan bagian; jarak kecil mengikat isi satu bagian |
| Bayangan | Tidak ada | Tidak ada elemen yang perlu "melayang" di alat kerja ini |
| Gerak | Bawaan Streamlit saja | MOTION 1: hover, fokus, dan indikator proses |

---

## 3. Struktur dan navigasi

- Dua tujuan navigasi saja: **Ringkasan semester** dan **Cek komentar**. Tidak ada menu ke halaman yang belum ada.
- Navigasi di bagian atas (`st.navigation` dengan posisi atas, jika versi Streamlit mendukung). Kalau tidak didukung, pakai sidebar dengan dua item ini saja, dan halaman aktif ditandai dengan huruf tebal + garis bawah warna `aksen-iklc`, bukan hanya beda warna.
- Nama aplikasi ditulis sebagai teks di kiri atas: **`[NAMA APLIKASI]`** (usulan kerja: "Rekap Masukan Aslab IKLC"). Logo: **`[LOGO IKLC]`**, hanya dipasang kalau file logo resmi diberikan; tidak dibuat sendiri.

---

## 4. Halaman 1: Ringkasan semester

**Tugas halaman ini:** membantu ketua IKLC menemukan komentar Negatif yang perlu ditindaklanjuti. Daftar Negatif adalah inti halaman; angka dan grafik membantu memilih bagian mana yang dibaca dulu.

### 4.1 Keadaan awal (belum ada file)

```text
┌──────────────────────────────────────────────────────────────┐
│ [NAMA APLIKASI]            Ringkasan semester · Cek komentar │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Ringkasan masukan praktikan                                 │
│  Unggah file feedback satu semester untuk melihat komentar   │
│  mana yang berisi kritik atau saran perbaikan.               │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  Seret file CSV ke sini, atau [ Pilih file feedback ]  │  │
│  │  Butuh kolom berisi teks masukan, misalnya "Masukan".  │  │
│  │  Kolom Mata Praktikum, Lab, dan Aslab dipakai untuk    │  │
│  │  ringkasan jika ada.                                   │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  [ Coba dengan data contoh ]   Data contoh sudah disamarkan. │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 4.2 Sedang memproses

- Teks: "Mengklasifikasikan [n] komentar. Ini bisa memakan waktu hingga 2 menit di laptop tanpa GPU."
- Progress bar Streamlit (`st.progress`) yang maju per batch, bukan spinner tanpa keterangan.

### 4.3 Hasil

```text
┌──────────────────────────────────────────────────────────────┐
│ [NAMA APLIKASI]            Ringkasan semester · Cek komentar │
├──────────────────────────────────────────────────────────────┤
│  Ringkasan masukan praktikan                                 │
│  File: [nama file] · [ Ganti file ]                          │
│  (jika data contoh) Ini data contoh yang sudah disamarkan.   │
│                                                              │
│  [n] komentar  ·  [n] Negatif ([x]%)  ·  [n] Netral  ·       │
│  [n] Positif                       ↑ hanya "Negatif" berwarna│
│                                                              │
│  Kritik yang paling jelas                                    │
│  ┃ "[kutipan komentar Negatif, keyakinan tertinggi]"         │
│  ┃  [Praktikum] · Lab [n] · [Aslab-xx]                       │
│  ┃ "[kutipan kedua]"                                         │
│  ┃ "[kutipan ketiga]"                                        │
│                                                              │
│  Praktikum mana yang paling banyak menerima kritik?          │
│  [Praktikum A] ███████▌▓▓▓░░░░░░░░░░░░░  Negatif [x]%        │
│  [Praktikum B] █████▌▓▓▓▓░░░░░░░░░░░░░░  Negatif [x]%        │
│  ...  (diurutkan dari persentase Negatif terbesar)           │
│  █ Negatif   ▓ Netral   ░ Positif                            │
│                                                              │
│  Komentar Negatif                                            │
│  [Praktikum ▾] [Lab ▾] [Aslab ▾] [☐ Hanya yang perlu dibaca] │
│  [☐ Tampilkan nama asli aslab]                               │
│  ┌──────────────────────────────┬────────┬───┬──────┬─────┐  │
│  │ Masukan                      │Praktik.│Lab│Aslab │Yakin│  │
│  │ [teks komentar panjang ...]  │ ...    │ 4 │Asl-03│ 0,92│  │
│  │ [teks ...]  perlu dibaca     │ ...    │ 2 │Asl-07│ 0,55│  │
│  └──────────────────────────────┴────────┴───┴──────┴─────┘  │
│                                                              │
│  [ Unduh hasil (CSV) ]                                       │
└──────────────────────────────────────────────────────────────┘
```

Semua `[n]`, `[x]`, dan teks dalam kurung siku adalah tempat data asli; tidak ada angka contoh yang ditulis di desain.

### 4.4 Rincian komponen

**Baris angka.** Satu baris teks, bukan empat kartu statistik. Hanya kata dan angka "Negatif" yang memakai warna `negatif` dan tebal 700; sisanya `teks`. Persen dihitung dari file yang diunggah.

**Kritik yang paling jelas (ciri khas).** Tiga komentar Negatif dengan keyakinan tertinggi, ditampilkan sebagai kutipan 18 px/600 dengan garis tepi kiri 3 px warna `negatif`. Garis tepi ini bermakna (menandai kelas Negatif), bukan hiasan. Di bawah setiap kutipan: praktikum, lab, dan kode aslab dalam `teks-redup`.

**Grafik proporsi per praktikum.**

- Dibuat dengan Altair supaya warna dan urutan segmen bisa diatur persis.
- Judul berupa pertanyaan yang dijawab grafik: "Praktikum mana yang paling banyak menerima kritik?"
- Urutan segmen dari kiri: Negatif, Netral, Positif. Negatif di kiri supaya panjangnya bisa dibandingkan dari titik nol yang sama.
- Baris diurutkan dari persentase Negatif terbesar.
- Celah 2 px warna `latar` di antara segmen (lihat catatan kontras).
- Persentase Negatif ditulis di ujung kanan setiap baris; tooltip menampilkan jumlah dan persen ketiga kelas.
- Legenda teks di bawah grafik.

**Tabel komentar Negatif.**

| Kolom | Isi | Lebar |
| --- | --- | --- |
| Masukan | Teks lengkap komentar | Paling lebar; teks panjang dibungkus |
| Praktikum | Nama mata praktikum | Sedang |
| Lab | Nomor lab | Sempit |
| Aslab | Kode (Aslab-01) atau nama asli jika saklar aktif | Sedang |
| Keyakinan | Angka 0,00 sampai 1,00, dua desimal | Sempit, rata kanan |
| Status | Tulisan "perlu dibaca" jika keyakinan < 0,6, kosong jika tidak | Sempit |

- Bawaan: diurutkan dari keyakinan tertinggi.
- Filter: Praktikum, Lab, Aslab (pilihan "Semua" sebagai bawaan), dan kotak centang "Hanya yang perlu dibaca".
- Kolom dipilih dari keputusan pengguna: komentarnya dulu, baru konteks (praktikum, lab, aslab), lalu seberapa yakin model.

**Saklar nama aslab.** `st.toggle` berlabel "Tampilkan nama asli aslab", bawaan mati. Saat mati, semua tempat (kutipan, tabel, filter, file unduhan) memakai kode Aslab-01 dan seterusnya. Kode ditetapkan berurutan menurut abjad nama, jadi sama setiap kali file yang sama diunggah.

**Tombol unduh.** `st.download_button` berlabel "Unduh hasil (CSV)". Isinya file asli ditambah kolom `label`, `keyakinan`, `perlu_dibaca`. Nama aslab di file unduhan mengikuti posisi saklar.

### 4.5 Keadaan khusus

| Keadaan | Yang ditampilkan |
| --- | --- |
| File bukan CSV atau rusak | "File ini tidak bisa dibaca sebagai CSV. Pastikan file diekspor dari Google Sheets sebagai CSV, lalu unggah ulang." |
| Tidak ada kolom "Masukan" | "Kolom masukan tidak ditemukan. Pilih kolom yang berisi teks komentar:" + pilihan kolom |
| Kolom Praktikum/Lab/Aslab tidak ada | Ringkasan per bagian itu disembunyikan, dengan catatan: "Kolom Lab tidak ada di file ini, jadi filter Lab tidak tersedia." |
| Ada baris masukan kosong | Dilewati, lalu dicatat: "[n] baris tanpa masukan dilewati." |
| Model gagal dimuat | "Model belum ditemukan di folder `models/`. Ikuti langkah unduh model di README, lalu muat ulang halaman." |
| Filter tidak menghasilkan apa pun | "Tidak ada komentar Negatif untuk [Praktikum], Lab [n]. Ubah filter untuk melihat bagian lain." |
| Semua komentar tidak ada yang Negatif | "Tidak ada komentar Negatif di file ini." Grafik tetap tampil |

---

## 5. Halaman 2: Cek komentar

**Tugas halaman ini:** menguji satu komentar dan melihat seberapa yakin model. Dipakai untuk uji cepat dan saat dosen mencoba kalimatnya sendiri.

### 5.1 Tata letak

```text
┌──────────────────────────────────────────────────────────────┐
│ [NAMA APLIKASI]            Ringkasan semester · Cek komentar │
├──────────────────────────────────────────────────────────────┤
│  Cek satu komentar                                           │
│  Tempel atau ketik satu masukan praktikan.                   │
│                                                              │
│  Komentar                                                    │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│  [ Cek sentimen ]                                            │
│                                                              │
│  ┃ "[komentar yang dicek, ditampilkan ulang sebagai kutipan]"│
│                                                              │
│  Negatif                         ← label besar, warna kelas  │
│                                                              │
│  Negatif  ████████████████████░░░░  [x]%                     │
│  Netral   ███░░░░░░░░░░░░░░░░░░░░░  [x]%                     │
│  Positif  ██░░░░░░░░░░░░░░░░░░░░░░  [x]%                     │
│                                                              │
│  (jika keyakinan < 0,6) Model ragu antara Negatif dan        │
│  Netral. Sebaiknya komentar ini dibaca sendiri.              │
└──────────────────────────────────────────────────────────────┘
```

### 5.2 Rincian

- Kotak teks memakai label yang terlihat ("Komentar"), bukan hanya placeholder.
- Tombol "Cek sentimen" nonaktif selama kotak kosong.
- Hasil: komentar ditampilkan ulang sebagai kutipan 18 px/600 (ciri khas), lalu label kelas tertinggi dalam 28 px/700 dengan warna kelasnya, lalu tiga bar keyakinan berurutan tetap (Negatif, Netral, Positif) dengan persen tertulis.
- Kalimat keraguan menyebut dua kelas teratas, supaya dosen melihat apa yang membuat model ragu.
- Komentar yang dicek **tidak disimpan**.

### 5.3 Keadaan khusus

| Keadaan | Yang ditampilkan |
| --- | --- |
| Belum ada input | Tombol nonaktif, tanpa pesan tambahan |
| Komentar 1 sampai 2 kata | Hasil tetap tampil, dengan catatan: "Komentar sangat pendek, hasilnya bisa kurang tepat." |
| Sedang memproses | "Memeriksa komentar..." di tempat hasil |
| Model gagal dimuat | Pesan yang sama dengan halaman Ringkasan |

---

## 6. Teks antarmuka

Semua teks berbahasa Indonesia yang lugas, dengan istilah lab (praktikan, aslab, praktikum). Tanpa emoji, tanpa tanda pisah panjang, tanpa tanda seru.

| Tempat | Teks |
| --- | --- |
| Judul halaman 1 | Ringkasan masukan praktikan |
| Penjelasan halaman 1 | Unggah file feedback satu semester untuk melihat komentar mana yang berisi kritik atau saran perbaikan. |
| Tombol unggah | Pilih file feedback |
| Tombol data contoh | Coba dengan data contoh |
| Label data contoh | Ini data contoh yang sudah disamarkan. |
| Judul kutipan | Kritik yang paling jelas |
| Judul grafik | Praktikum mana yang paling banyak menerima kritik? |
| Judul tabel | Komentar Negatif |
| Saklar | Tampilkan nama asli aslab |
| Filter centang | Hanya yang perlu dibaca |
| Tombol unduh | Unduh hasil (CSV) |
| Judul halaman 2 | Cek satu komentar |
| Penjelasan halaman 2 | Tempel atau ketik satu masukan praktikan. |
| Tombol cek | Cek sentimen |

Pesan keadaan khusus ada di tabel 4.5 dan 5.3.

---

## 7. Aksesibilitas dan layar kecil

- **Kontras:** semua pasangan warna sudah dicek (bagian 2.1). Pasangan baru, termasuk warna resmi IKLC, wajib dicek dulu.
- **Warna bukan satu-satunya penanda:** label selalu ditulis ("Negatif"), persen ditulis, dan "perlu dibaca" berupa teks.
- **Keyboard:** semua kontrol memakai widget bawaan Streamlit (tombol, select, toggle, uploader), yang bisa dipakai dengan Tab, Enter, dan Spasi. Cincin fokus memakai `aksen-iklc` (8,18:1 terhadap latar). Jangan menghapus outline fokus lewat CSS.
- **Layar kecil (HP):** kolom Streamlit otomatis bertumpuk. Grafik memakai lebar penuh wadah. Tabel boleh digulir ke samping di dalam tabel itu sendiri, tapi halaman tidak boleh ikut melebar. Tombol minimal setinggi 44 px.
- **Zoom 200%:** teks tidak boleh terpotong; ukuran huruf tidak dipatok di elemen yang membungkus teks panjang.

---

## 8. Yang sengaja tidak dipakai

| Tidak dipakai | Alasan |
| --- | --- |
| Empat kartu statistik di atas | Pola dasbor template; satu baris angka sudah cukup dan tidak bersaing dengan daftar Negatif |
| Grafik donut | Sulit membandingkan proporsi antar-praktikum |
| Gradien, glow, efek kaca, bayangan besar | Tidak ada fungsi hierarki di alat ini |
| Ikon bintang, kilau, robot, atau lencana "AI" | Tidak menjelaskan apa pun tentang fitur |
| Emoji di judul, tombol, atau pesan | Mengganggu nada kerja dan bersaing dengan teks praktikan |
| Angka atau nama contoh yang dibuat-buat | Desain memakai `[n]`; demo memakai data contoh yang disamarkan dan diberi label |
| Halaman "Tentang model" | Sudah diputuskan tidak dibuat; metrik model ada di laporan |
| Animasi masuk atau berulang | MOTION 1; tidak ada yang perlu digerakkan |

---

## 9. Cek sebelum prototipe dianggap selesai

- [ ] Aplikasi dijalankan, dan setiap kontrol dicoba satu per satu: unggah file, data contoh, ganti file, ketiga filter, centang "perlu dibaca", saklar nama, unduh CSV, kotak komentar, tombol cek. Hasil setiap percobaan dicatat.
- [ ] Semua keadaan khusus di 4.5 dan 5.3 dicoba (file rusak, tanpa kolom Masukan, filter kosong, model tidak ada, komentar sangat pendek).
- [ ] Saklar nama mati: tidak ada nama asli di kutipan, tabel, filter, maupun file unduhan.
- [ ] Data contoh selalu berlabel "contoh"; tidak ada angka atau nama yang dibuat-buat.
- [ ] Kontras warna resmi IKLC sudah dicek sebelum menggantikan warna sementara.
- [ ] Dicoba di lebar HP: tidak ada halaman yang melebar ke samping, tombol mudah ditekan.
- [ ] Semua kontrol bisa dipakai hanya dengan keyboard, dan fokus selalu terlihat.
- [ ] Tidak ada tanda pisah panjang, emoji, atau tanda seru di teks antarmuka.

---

## 10. Hal yang masih terbuka

- Warna resmi IKLC (kode heks) dan file logo resmi. Sampai ada, pakai `#7DB3E8` dan nama aplikasi sebagai teks.
- Nama aplikasi final (usulan kerja: "Rekap Masukan Aslab IKLC").
- Versi Streamlit yang dipakai, karena menentukan cara memasang font Nunito dan posisi navigasi atas.
