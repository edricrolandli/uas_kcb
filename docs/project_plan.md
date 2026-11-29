# Rancangan Tugas Besar KCB: Analisis Sentimen Feedback Aslab IKLC

> Versi rancangan: 29 November 2026 · Status: draf untuk didiskusikan kelompok, sebelum pembagian tugas.

Aplikasi ini mengklasifikasikan masukan praktikan untuk asisten laboratorium (aslab) IKLC ke dalam **Positif, Netral, atau Negatif** dengan model **IndoBERTweet** yang di-fine-tune. Hasilnya diringkas untuk **ketua IKLC** supaya masukan yang perlu ditindaklanjuti bisa ditemukan cepat setiap semester.

---

## 1. Ringkasan keputusan

| Keputusan | Pilihan |
| --- | --- |
| Pengguna utama | Ketua IKLC |
| Kelas sentimen | 3 kelas: Positif, Netral, Negatif |
| Komentar campuran (puji + "tapi…") | **Negatif** (ada kritik/saran perbaikan sedikit pun) |
| Ucapan umum ("semangat", "terima kasih", "tidak ada masukan") | **Netral** |
| Data latih | File *Feedback Aslab IKLC – Ganjil 2026/2027* (760 baris) |
| Data uji semester lain | Teks dari file *Form Feedback Asisten Laboratorium IKLC (Responses)* (±500 jawaban bermakna) |
| Pelabelan | 2 pelabel untuk semua komentar, beda pendapat diputuskan anggota ketiga, tanpa bantuan LLM |
| Metode utama | Neural Network: fine-tune **IndoBERTweet** |
| Pembanding (baseline) | Kamus sentimen **InSet** (tanpa training) |
| Pembanding ML klasik | Tidak diimplementasikan; dibandingkan secara argumen di laporan (sesuai panduan: "bandingkan secara singkat") |
| Evaluasi | 5-fold cross-validation + uji di file semester lain |
| Uji kebutuhan pengguna | 2–3 orang di luar kelompok: tugas uji, skor SUS, wawancara singkat |
| Kelas tidak seimbang | Bobot kelas pada fungsi loss |
| Fitur aplikasi | Unggah CSV → ringkasan · Cek satu komentar · Unduh hasil |
| Nama aslab | Tampil hanya untuk ketua IKLC di aplikasi; disamarkan di laporan, slide, dan video |
| Deployment | Prototipe lokal (Streamlit) + petunjuk menjalankan; Hugging Face Spaces opsional |
| Izin data | Ketua IKLC adalah anggota kelompok (lihat catatan konflik kepentingan di bagian 11) |

---

## 2. Masalah dan pengguna

**Masalah.** Setiap semester, praktikan mengisi feedback untuk aslab. Semester Ganjil 2026/2027 saja ada **760 masukan untuk 17 aslab di 6 mata praktikum**. Saat ini masukan dibaca dan dikurasi manual (sheet sudah punya kolom "Sembunyikan masukan dari laporan" dan "Anomali"). Masukan yang berisi kritik penting mudah tenggelam di antara ratusan pujian singkat.

**Pengguna.** Ketua IKLC, yang perlu:
- tahu proporsi masukan positif, netral, dan negatif per mata praktikum, per lab, dan per aslab;
- langsung menemukan daftar masukan negatif yang perlu ditindaklanjuti;
- menghemat waktu membaca ratusan komentar setiap semester.

**Kenapa perlu AI.** Kolom angka (Likert) dan "Mau diajar lagi" tidak mewakili isi komentar. Contoh dari data: komentar *"tempo mengajar terlalu cepat dengan materi yang sulit dipahami"* menjawab "Mau diajar lagi: Ya". Kritik hanya bisa ditangkap dari teks. Kamus kata sederhana juga tidak cukup, karena kritik sering halus dan bercampur pujian (*"Sudah mantap dalam mengajar, paling temponya sedikit dicepetin aja"*).

---

## 3. Formulasi

| Komponen | Formulasi |
| --- | --- |
| Input | Teks masukan praktikan (satu komentar, atau file CSV satu semester) |
| Output | Label Positif / Netral / Negatif + tingkat keyakinan per komentar; ringkasan per praktikum, lab, dan aslab; daftar komentar negatif |
| Asumsi | Komentar berbahasa Indonesia informal; satu komentar ditujukan ke satu aslab; label pedoman (bagian 5) mewakili cara ketua IKLC menilai masukan |
| Batasan | Tidak mengklasifikasikan aspek (penjelasan, jadwal, dll.); tidak menilai kinerja atau meranking aslab; tidak dipakai untuk keputusan SDM; bahasa selain Indonesia/campuran ringan di luar cakupan |

**Kriteria keberhasilan (target awal, disepakati kelompok sebelum training):**

| Kriteria | Target |
| --- | --- |
| Kesepakatan dua pelabel (Cohen's kappa) | ≥ 0,60 |
| Macro-F1 IndoBERTweet (rata-rata 5 fold) | ≥ 0,75 |
| Recall kelas Negatif | ≥ 0,75 (kritik sebisa mungkin tidak terlewat) |
| Dibanding InSet | Macro-F1 lebih tinggi minimal 0,10 |
| Uji semester lain | Macro-F1 turun tidak lebih dari 0,10 dari hasil cross-validation |
| Waktu klasifikasi | < 1 detik per komentar; < 2 menit untuk 760 komentar di laptop tanpa GPU |
| Kebutuhan pengguna (uji 2–3 orang luar kelompok) | Semua tugas uji berhasil; skor SUS ≥ 68 (batas umum "di atas rata-rata") |

---

## 4. Data

### 4.1 File latih: Ganjil 2026/2027 (760 baris)

| Kolom | Dipakai? | Keterangan |
| --- | --- | --- |
| Masukan | **Ya, teks utama** | 721 teks unik; median 9 kata; 103 komentar ≤ 3 kata |
| Mata Praktikum, Kode MK, Lab | Ya, untuk ringkasan | 6 praktikum, 6 lab |
| Aslab | Ya, untuk ringkasan ketua | 17 aslab; disamarkan di laporan |
| Stambuk | Tidak | Tidak relevan untuk sentimen |
| 5 skor Likert, Mau diajar lagi | Tidak sebagai label | Hanya untuk analisis tambahan (lihat 8.5) |
| Sembunyikan, Anomali | Tidak | Kosong |

Temuan awal dari pemeriksaan data:
- 73 baris adalah komentar kembar (mis. "sudah cukup baik", "tidak ada masukan").
- Perkiraan dari 40 sampel acak (dengan aturan di bagian 5): Positif ±45–50%, Negatif ±30% (termasuk campuran), Netral ±20%. Angka pasti diketahui setelah pelabelan.

### 4.2 File uji semester lain: Form Responses (258 baris)

- Hanya 3 kolom teks yang dipakai: "Seberapa bagus cara aslab mengajar?", "Apa kendala atau kekurangan…?", "Apakah ada saran spesifik…?".
- Setiap jawaban dilabeli sebagai satu komentar terpisah. Jawaban kosong dan isian seperti "-" dibuang (tersisa ±500 jawaban bermakna).
- Karena tenggat 6 Desember, yang dilabeli dan dipakai sebagai uji semester lain hanya **sampel acak 200 jawaban** dari ±500 itu.
- Catatan: pertanyaannya berbeda dengan file 2026 (pertanyaan "kendala" memancing jawaban negatif). Jadi distribusi kelasnya akan berbeda, dan itu dilaporkan.
- File ini **tidak dipakai untuk training sama sekali**.

---

## 5. Pedoman pelabelan

### 5.1 Definisi kelas

| Kelas | Definisi | Contoh dari data |
| --- | --- | --- |
| **Positif** | Pujian yang **menilai** aslab atau cara mengajarnya, tanpa kritik atau saran perbaikan sama sekali | "Penjelasan mudah dipahami, enjoy, santai, tugas ga banyak, overall sangat baik" · "Pertahankan kebiasaan membantu yang kesusahan" · "[aslab] sangat baik, sangat pintar, sangat menguasai kelas" |
| **Negatif** | Mengandung **kritik, keluhan, atau saran perbaikan**, sekecil apa pun, termasuk jika dicampur pujian | "Pelan pelan bg, jgn terlalu cepat" · "Sudah mantap dalam mengajar, paling temponya sedikit dicepetin aja" · "Mungkin saran saya adalah menambahkan lebih banyak latihan atau contoh soal." |
| **Netral** | Tidak menilai: tidak ada masukan, ucapan terima kasih/semangat/doa, kalimat umum, atau isian tidak bermakna | "menurut pendapat saya sih tidak ada" · "semangatt kakak" · "terima kasih banyak kak untuk selama ini" · "Be yourself and never surender" · "Kwkwkwkkwkwkwkkw" |

### 5.2 Aturan keputusan (diikuti berurutan)

1. Ada kritik, keluhan, atau saran perbaikan (kata seperti "tapi", "namun", "mungkin bisa", "sebaiknya", "jangan", "kurang", "terlalu", "tolong")? → **Negatif**.
2. Tidak ada kritik, dan ada penilaian baik tentang aslab atau cara mengajar? → **Positif**.
3. Selain itu → **Netral**.

### 5.3 Kasus sulit (sepakati sebelum mulai)

| Kasus | Contoh | Label |
| --- | --- | --- |
| Saran "pertahankan" | "Pertahankan cara ngajarnya" | Positif (bukan perbaikan) |
| Saran umum yang tidak mengkritik | "Jika memungkinkan ada visualisasi" | Negatif (saran perbaikan) |
| Menyalahkan diri sendiri | "bang [aslab] the bestt, cuma saya aja kadang yang kurang paham materi" | Positif (kritiknya bukan untuk aslab) |
| Keluhan tentang mata kuliah atau jadwal, bukan aslab | "mata kuliah ini adalah mata kuliah terberat…" · "jam nya jam rawan ngantuk" | Negatif (tetap perlu diketahui ketua IKLC) |
| Permintaan samar | "Mohon ditingkatkan lagi" | Negatif |
| Ucapan + pujian | "makasih bang udah ngajarin kami, abang orangnya asik" | Positif (ada penilaian) |
| Ucapan + harapan ketemu lagi | "see u next sem bg" | Netral |
| Sarkasme | (jika ditemukan) | Diputuskan saat adjudikasi, dicatat sebagai kasus sulit |

### 5.4 Proses pelabelan

1. **Kalibrasi:** kedua pelabel melabeli 50 komentar yang sama, bandingkan, diskusikan perbedaan, lalu perbarui pedoman ini.
2. **Pelabelan penuh:** kedua pelabel melabeli seluruh 760 komentar secara terpisah, tanpa melihat label satu sama lain dan tanpa melihat skor Likert.
3. **Hitung Cohen's kappa.** Jika < 0,60, ulangi kalibrasi dengan kasus yang paling sering berbeda.
4. **Adjudikasi:** komentar yang labelnya berbeda diputuskan anggota ketiga.
5. **File lama** (±500 jawaban) dilabeli dengan cara yang sama setelah file 2026 selesai.
6. Tidak memakai ChatGPT atau LLM lain dalam proses ini.

Perkiraan beban: ±3–4 jam per pelabel untuk 760 komentar, ±2 jam untuk file lama.

---

## 6. Flow keseluruhan proyek

1. **Persiapan data:** salin kolom yang dipakai, simpan nama aslab hanya di file kerja privat, buat ID komentar.
2. **Pelabelan** (bagian 5) → file berlabel + nilai kappa.
3. **Preprocessing** (bagian 7.1).
4. **Baseline InSet** dijalankan di seluruh data berlabel.
5. **Fine-tune IndoBERTweet** dengan 5-fold cross-validation.
6. **Training model final** di seluruh data 2026 dengan pengaturan terbaik.
7. **Uji semester lain** di file lama berlabel.
8. **Analisis kesalahan** dan analisis tambahan.
9. **Aplikasi Streamlit** memakai model final.
10. **Uji kebutuhan pengguna** dengan 2–3 orang di luar kelompok (bagian 8.4).
11. **Laporan, slide, video.**

Diagram alur proyek (dipakai di laporan dan slide; render dengan mermaid.live, VS Code, atau GitHub, lalu simpan sebagai gambar):

```mermaid
flowchart TD
  A["File feedback 2026<br/>760 komentar"] --> B["Persiapan data<br/>ID komentar, kolom yang dipakai"]
  B --> C["Kalibrasi 50 komentar<br/>2 pelabel"]
  C --> D["Pelabelan penuh<br/>2 pelabel terpisah"]
  D --> E{"Kappa ≥ 0,60?"}
  E -- tidak --> C
  E -- ya --> F["Adjudikasi<br/>anggota ketiga"]
  F --> G["Preprocessing<br/>nama → token aslab, slang, emoji"]
  G --> H["Baseline kamus InSet"]
  G --> I["Fine-tune IndoBERTweet<br/>5-fold cross-validation"]
  H --> J["Bandingkan macro-F1"]
  I --> J
  J --> K["Model final<br/>dilatih di seluruh data 2026"]
  K --> L["Uji di file semester lain"]
  K --> M["Aplikasi Streamlit"]
  M --> N["Uji kebutuhan pengguna<br/>2–3 orang luar kelompok"]
  L --> O["Analisis kesalahan,<br/>laporan, slide, video"]
  N --> O
```

---

## 7. Metode

### 7.1 Preprocessing

| Langkah | Dilakukan? | Alasan |
| --- | --- | --- |
| Huruf kecil | Ya | Model yang dipakai versi *uncased* |
| Nama dan panggilan aslab → token `[aslab]` | **Ya, wajib** | Supaya model tidak belajar "nama X = positif". Daftar nama dan panggilan (mis. "kak [nama]", "bang [nama]") disusun dari kolom Aslab |
| Huruf berulang dipendekkan ("semangatt", "kerenn") | Ya | Mengurangi variasi kata |
| Normalisasi singkatan dan slang kecil ("bg"→"bang", "jgn"→"jangan", "sikit"→"sedikit") | Ya, kamus kecil buatan sendiri | Bahasa praktikan sangat informal |
| Emoji diubah jadi teks | Ya | Emoji membawa sentimen (🔥, 😔) |
| Stemming dan buang stopword | **Tidak** | Kata seperti "tidak", "kurang", "terlalu" penting untuk sentimen; IndoBERTweet bekerja dengan kalimat utuh |
| Komentar kembar | Dikelompokkan | Teks yang sama selalu masuk fold yang sama (lihat 8.1) |

### 7.2 Model utama: IndoBERTweet

- Model: `indolem/indobertweet-base-uncased` (Hugging Face), ditambah lapisan klasifikasi 3 kelas.
- **Arsitektur** (dijelaskan di laporan dan slide sebagai bukti teknis Neural Network):

```mermaid
flowchart LR
  A["Komentar setelah preprocessing"] --> B["Tokenizer IndoBERTweet<br/>[CLS] token-token [SEP], dipotong/dipadding ke 128"]
  B --> C["Encoder transformer<br/>12 lapisan, hidden 768, 12 attention head<br/>(ukuran BERT-base, ±110 juta parameter)"]
  C --> D["Vektor [CLS] (768 angka)<br/>= ringkasan makna kalimat"]
  D --> E["Dropout"]
  E --> F["Lapisan linear 768 → 3"]
  F --> G["Softmax<br/>P(Positif), P(Netral), P(Negatif)"]
```

  - Seluruh lapisan encoder ikut di-fine-tune (bukan dibekukan), karena gaya bahasa feedback praktikan berbeda dengan tweet umum.
  - Lapisan linear 768 → 3 adalah satu-satunya bagian yang dilatih dari nol.
  - Label akhir = kelas dengan probabilitas tertinggi; probabilitas itu juga dipakai sebagai "tingkat keyakinan" di aplikasi.
- Alasan memilih IndoBERTweet:
  - Dilatih dari tweet berbahasa Indonesia, jadi paham bahasa informal, singkatan, dan typo seperti di komentar praktikan.
  - Membaca konteks kalimat, sehingga bisa membedakan "terlalu cepat" (kritik) dari "cepat tanggap" (pujian), dan menangkap pola "bagus, tapi…".
- Pengaturan awal (disesuaikan saat percobaan):

| Parameter | Nilai awal |
| --- | --- |
| Panjang maksimum token | 128 |
| Learning rate | 2e-5 |
| Batch size | 16 |
| Epoch | 3–5, berhenti lebih awal jika loss validasi naik |
| Loss | Cross-entropy dengan bobot kelas (kebalikan frekuensi kelas) |
| Seed | Tetap, supaya hasil bisa diulang |
| Perangkat | Google Colab GPU T4 |

- Di setiap fold, 10% data latih disisihkan sebagai validasi untuk early stopping.
- Setelah cross-validation, model final dilatih ulang di seluruh 760 komentar dengan pengaturan terbaik, lalu disimpan untuk aplikasi.

### 7.3 Pembanding: kamus sentimen InSet

- Setiap kata yang cocok di kamus InSet diberi bobot positif atau negatif; skor komentar = jumlah bobot.
- Skor > 0 → Positif, skor < 0 → Negatif, skor = 0 → Netral.
- Kegunaannya: menunjukkan apakah model yang dilatih memang lebih baik dari pendekatan kamus tanpa training.
- Kelemahan yang diharapkan terlihat: komentar campuran ("mantap, tapi terlalu cepat") cenderung dinilai positif oleh kamus, padahal menurut pedoman negatif.

### 7.4 Argumen pemilihan metode (untuk laporan)

| Alternatif | Kenapa tidak dipilih sebagai metode utama |
| --- | --- |
| Kamus sentimen (InSet) | Tidak memahami konteks dan aturan "campuran = negatif"; diimplementasikan sebagai baseline |
| ML klasik (TF-IDF + Logistic Regression/SVM) | Memperlakukan kata terpisah, sehingga lemah terhadap negasi dan kalimat campuran. Tidak diimplementasikan; dibahas sebagai alternatif yang masuk akal |
| Sistem Pakar / aturan buatan | Pola kritik praktikan terlalu beragam untuk ditulis manual |

> Catatan: panduan meminta laporan **"membandingkan secara singkat dengan satu alternatif yang masuk akal"**. Tabel di atas sudah memenuhi itu sebagai argumen, ditambah baseline InSet yang benar-benar dijalankan. Risiko kecil: kalau dosen meminta angka untuk ML klasik, TF-IDF + Logistic Regression bisa ditambahkan dalam ±1 hari.

---

## 8. Evaluasi

### 8.1 Pembagian data

- **Stratified group 5-fold cross-validation** pada 760 komentar 2026: proporsi kelas sama di setiap fold, dan komentar kembar selalu berada di fold yang sama supaya tidak bocor.
- **Uji semester lain:** model final diuji di file lama berlabel.

### 8.2 Efektivitas

- Macro-F1 (utama), precision, recall, dan F1 per kelas, serta confusion matrix.
- Dilaporkan sebagai rata-rata ± simpangan baku dari 5 fold.
- IndoBERTweet dibandingkan dengan InSet di data yang sama.
- **Analisis kesalahan:** 10–15 komentar yang salah diklasifikasikan, dikelompokkan menurut penyebab (campuran, kritik halus, sarkasme, menyalahkan diri sendiri, slang).

### 8.3 Efisiensi

- Waktu klasifikasi per komentar dan untuk 760 komentar, di laptop tanpa GPU.
- Perbandingan dengan waktu membaca manual: ketua IKLC mengukur waktu membaca dan menandai 100 komentar secara manual, lalu dibandingkan dengan waktu memakai aplikasi.

### 8.4 Uji kebutuhan pengguna (oleh orang di luar kelompok)

Pengguna utamanya ketua IKLC, yang juga anggota kelompok. Supaya penilaian kebutuhan pengguna tidak terlihat seperti menilai diri sendiri, aplikasi diuji oleh **2–3 orang di luar kelompok** yang paham proses feedback lab, misalnya aslab senior, koordinator praktikum, atau dosen penanggung jawab lab.

- **Tugas yang diberikan** (memakai file contoh anonim):
  1. Unggah CSV dan sebutkan praktikum dengan proporsi komentar Negatif terbesar.
  2. Temukan 5 komentar Negatif untuk satu praktikum tertentu.
  3. Cek satu komentar buatan sendiri dan nilai apakah labelnya masuk akal.
- **Yang diukur:**
  - Berhasil atau tidaknya tiap tugas, dan waktu penyelesaiannya.
  - Skor **SUS** (System Usability Scale, 10 pertanyaan, skala 0–100).
  - Wawancara singkat: apa yang membantu, apa yang membingungkan, apakah ringkasan ini akan dipakai setiap semester.
- Masukan dari uji ini dicatat di log revisi (bagian 14) beserta perubahan yang dilakukan.
- Siapa 2–3 penguji ini ditentukan saat pembagian tugas (lihat bagian 15).

### 8.5 Analisis tambahan (opsional, bagus untuk pembahasan)

- Seberapa sering komentar Negatif datang dari praktikan yang menjawab "Mau diajar lagi: Ya". Ini memperkuat argumen bahwa skor angka saja tidak cukup.

### 8.6 Kasus batas yang diuji

| Kasus | Contoh |
| --- | --- |
| Komentar sangat pendek | "mantap", "Mohon ditingkatkan lagi" |
| Pujian panjang dengan satu kritik kecil di akhir | "over all … sudah bagus sekali, cuma terkadang … cepet bgt ngetiknya" |
| Kritik untuk diri sendiri atau mata kuliah | "cuma saya aja yang kurang paham materi" |
| Slang dan huruf berulang | "pelankan sikit aja kak kalo ngetiknya" |
| Teks tidak bermakna | "Kwkwkwkkwkwkwkkw" |

---

## 9. Aplikasi (prototipe Streamlit)

> Desain tampilan (warna, font, tata letak tiap halaman, teks antarmuka, keadaan khusus) ada di `ui_design.md`. Bagian ini hanya fungsinya.

### 9.1 Fitur

1. **Unggah CSV → ringkasan**
   - Unggah file feedback satu semester; aplikasi mencari kolom "Masukan" (jika tidak ada, pengguna memilih kolom teks secara manual).
   - Menampilkan persentase Positif/Netral/Negatif per mata praktikum, per lab, dan per aslab.
   - Daftar komentar Negatif, bisa disaring per praktikum, lab, atau aslab, diurutkan dari keyakinan tertinggi.
2. **Cek satu komentar**
   - Ketik atau tempel satu komentar → label + tingkat keyakinan ketiga kelas. Dipakai untuk demo langsung.
3. **Unduh hasil**
   - File CSV asli ditambah kolom label dan keyakinan.

### 9.2 Flow aplikasi

1. Ketua IKLC membuka aplikasi dan memilih menu.
2. Menu **Unggah CSV**: unggah file → validasi kolom → preprocessing yang sama dengan training → model memprediksi semua komentar → tampil ringkasan dan daftar Negatif → tombol unduh.
3. Menu **Cek satu komentar**: ketik teks → preprocessing → prediksi → tampil label dan keyakinan.
4. Komentar dengan keyakinan rendah (mis. < 0,6) diberi tanda "perlu dibaca manual".

Diagram alur aplikasi:

```mermaid
flowchart TD
  S(["Ketua IKLC membuka aplikasi"]) --> P{"Pilih menu"}
  P -- "Unggah CSV" --> U["Unggah file feedback"]
  U --> V{"Ada kolom Masukan?"}
  V -- tidak --> W["Pengguna memilih kolom teks"]
  V -- ya --> X["Preprocessing<br/>sama dengan saat training"]
  W --> X
  X --> Y["Model memprediksi semua komentar"]
  Y --> Z["Ringkasan per praktikum, lab, aslab<br/>+ daftar komentar Negatif"]
  Z --> R["Komentar berkeyakinan < 0,6<br/>ditandai perlu dibaca manual"]
  R --> DL["Unduh CSV hasil"]
  P -- "Cek satu komentar" --> T["Ketik atau tempel komentar"]
  T --> X2["Preprocessing"]
  X2 --> Y2["Prediksi"]
  Y2 --> Q["Tampil label + keyakinan 3 kelas"]
```

### 9.3 Deployment (rekomendasi)

| Opsi | Status | Alasan |
| --- | --- | --- |
| **Lokal di laptop** + `requirements.txt` + petunjuk menjalankan di README | **Wajib** | Panduan meminta kode sumber dan petunjuk agar dosen bisa mencoba; nama aslab tetap aman di laptop ketua |
| Hugging Face Spaces | Opsional, kalau sempat | Memberi link yang bisa langsung dicoba dosen. Jika dipublikasikan, aplikasi berjalan dalam **mode samaran** (nama aslab diganti kode) dan hanya memakai contoh data yang sudah disamarkan |

Model (±500 MB) disimpan di luar repositori kode (mis. Google Drive atau Hugging Face privat), dan README menjelaskan cara mengunduhnya.

### 9.4 Contoh masukan dan keluaran (diminta panduan agar dosen bisa mencoba)

- **File contoh** `data/sample_feedback_anonymized.csv`: 20–30 baris yang dipilih dari data 2026, mencakup ketiga kelas dan beberapa kasus sulit. Nama aslab diganti kode (Aslab-01, dst.), panggilan di teks diganti `[aslab]`, dan nama praktikan diganti `[nama]`. **CSV asli tidak pernah ikut dikumpulkan.**
- **Contoh di README dan slide** (kolom "Keluaran model" diisi setelah model final jadi):

| Masukan | Label menurut pedoman | Keluaran model |
| --- | --- | --- |
| "Penjelasan mudah dipahami, enjoy, santai, tugas ga banyak, overall sangat baik" | Positif | *(diisi setelah training)* |
| "Sudah mantap dalam mengajar, paling temponya sedikit dicepetin aja" | Negatif (campuran) | *(diisi setelah training)* |
| "pelankan sikit aja kak kalo ngetiknya" | Negatif | *(diisi setelah training)* |
| "terima kasih banyak kak untuk selama ini" | Netral | *(diisi setelah training)* |
| "bang [aslab] the bestt, cuma saya aja kadang yang kurang paham materi" | Positif (kasus sulit) | *(diisi setelah training)* |

- **Cara membaca hasil** (dijelaskan di README dan saat demo): label = kelas dengan keyakinan tertinggi; keyakinan < 0,6 berarti model ragu dan komentar sebaiknya dibaca manual; daftar Negatif diurutkan dari yang paling yakin.

### 9.5 Struktur kode yang dikumpulkan

```text
uas_kcb/
├── README.md                  # cara instal, unduh model, menjalankan, contoh masukan-keluaran
├── requirements.txt
├── app.py                     # aplikasi Streamlit
├── src/
│   ├── preprocess.py          # normalisasi slang, nama → [aslab], emoji → teks
│   ├── inset_baseline.py      # baseline kamus InSet
│   └── predict.py             # memuat model dan memprediksi
├── notebooks/
│   ├── 01_eda.ipynb           # eksplorasi data dan distribusi label
│   ├── 02_finetune_cv.ipynb   # fine-tune IndoBERTweet, 5-fold
│   └── 03_cross_semester_test.ipynb
├── data/
│   └── sample_feedback_anonymized.csv
├── docs/
│   └── labeling_guidelines.md   # salinan bagian 5
└── models/                    # tidak di-commit; diunduh lewat link di README
```

- Repositori GitHub dibuat **privat**; dosen diberi akses atau kode dikumpulkan sebagai file zip.
- Data berlabel asli disimpan di folder privat kelompok, tidak di repositori.

---

## 10. Kemungkinan yang bisa terjadi dan rencana cadangan

| Kemungkinan | Tanda | Rencana |
| --- | --- | --- |
| Kesepakatan pelabel rendah | Kappa < 0,60 | Kalibrasi ulang dengan kasus yang paling sering berbeda; perjelas aturan 5.2 dan 5.3 |
| Kelas Netral terlalu kecil atau ambigu | < 80 komentar, F1 netral sangat rendah | Laporkan; pertimbangkan menggabungkan Netral ke Positif sebagai eksperimen tambahan |
| IndoBERTweet overfit | Akurasi latih tinggi, validasi turun setelah epoch 2 | Kurangi epoch, naikkan dropout, atau bekukan sebagian lapisan |
| Hasil antar-fold sangat beda | Simpangan baku macro-F1 > 0,05 | Laporkan sebagai keterbatasan data kecil; cek fold mana yang bermasalah |
| IndoBERTweet tidak jauh lebih baik dari InSet | Selisih macro-F1 < 0,10 | Laporkan jujur; analisis kenapa (mis. komentar terlalu pendek) |
| Akurasi turun di file lama | Macro-F1 turun > 0,10 | Bahas perbedaan pertanyaan dan gaya bahasa antar-semester |
| Kuota GPU Colab habis | Sesi terputus | Simpan checkpoint per fold di Google Drive; kurangi panjang token ke 64 (median komentar hanya 9 kata) |
| Aplikasi lambat di CPU | > 2 menit untuk 760 komentar | Prediksi dalam batch; pertimbangkan ekspor ke ONNX |
| Dosen meminta pembanding ML | Pertanyaan saat progres | Tambahkan TF-IDF + Logistic Regression (±1 hari) |
| Model belajar nama aslab | Prediksi berubah saat nama diganti | Pastikan penggantian nama ke `[aslab]` berjalan; uji dengan mengganti nama di beberapa komentar |

---

## 11. Etika dan privasi

- **Sumber data:** feedback internal IKLC yang dikumpulkan untuk evaluasi lab, lalu dipakai ulang untuk tugas kuliah dengan persetujuan ketua IKLC.
- **Konflik kepentingan:** ketua IKLC adalah anggota kelompok sekaligus salah satu aslab yang dinilai di data. Karena itu:
  - komentar untuk aslab yang juga anggota kelompok dilabeli oleh anggota lain, bukan oleh aslab yang bersangkutan;
  - hasil aplikasi tidak dipakai untuk menilai, meranking, atau mengambil keputusan tentang aslab.
- **Nama aslab:** tampil hanya di aplikasi lokal untuk ketua IKLC; diganti kode (Aslab-01, dst.) di laporan, slide, video, dan versi publik.
- **Praktikan:** data tidak memuat nama praktikan. Nama praktikan yang kebetulan muncul di teks (mis. menyebut dirinya sendiri) diganti `[nama]` sebelum dipakai di laporan.
- **Penyimpanan:** CSV tidak diunggah ke Kaggle, GitHub publik, atau layanan AI lain.
- **Kesalahan model:** komentar kritik yang terlewat (salah jadi Positif) bisa membuat masalah tidak ditindaklanjuti. Karena itu recall Negatif dijadikan target khusus, dan komentar berkeyakinan rendah ditandai untuk dibaca manual.

---

## 12. Antisipasi pertanyaan dosen

| Pertanyaan | Jawaban singkat |
| --- | --- |
| Kenapa tidak dibaca manual saja? | 760 komentar untuk 17 aslab setiap semester. Aplikasi meringkas per praktikum dan langsung menyaring kritik; efisiensinya diukur di 8.3. |
| Kenapa tidak pakai skor Likert atau "mau diajar lagi"? | Tidak mewakili isi komentar: kritik sering datang dari praktikan yang memberi nilai tinggi (contoh di bagian 2). |
| Labelnya dari mana, valid tidak? | Dua pelabel manusia dengan pedoman tertulis, diukur dengan Cohen's kappa, beda pendapat diadjudikasi. Tanpa LLM. |
| Kenapa IndoBERTweet? | Komentarnya informal (slang, singkatan, typo); IndoBERTweet dilatih dari teks media sosial Indonesia dan memahami konteks kalimat. |
| Kenapa komentar campuran dianggap negatif? | Tujuan pengguna adalah menemukan hal yang perlu diperbaiki; kritik sekecil apa pun relevan untuk ketua IKLC. |
| Data 760 cukup? | Cukup untuk fine-tune model pralatih; hasil dilaporkan dengan 5-fold dan uji semester lain supaya tidak terlalu optimistis. |
| Bagaimana dengan privasi aslab? | Nama disamarkan di semua publikasi, aplikasi tidak meranking aslab, dan data tidak dipublikasikan. |
| Kamu ketua lab sekaligus aslab, tidak bias? | Komentar untuk anggota kelompok dilabeli orang lain, dan hasilnya tidak dipakai untuk menilai aslab. |

---

## 13. Rencana kerja: 29 November sampai 6 Desember 2026

Tenggat semua luaran: **Minggu, 6 Desember 2026**. Jadwal harian lengkap per peran ada di halaman pembagian tugas (artifact "Pembagian Tugas Sentimen Aslab").

| Hari | Titik serah |
| --- | --- |
| Min, 29 Nov | Peran dan pedoman label disepakati; kalibrasi 50 komentar |
| Sen, 30 Nov | 760 komentar dilabeli dua kali |
| Sel, 1 Des | Label final (setelah adjudikasi) dan skrip preprocessing |
| Rab, 2 Des | Hasil 5-fold dan model final; sampel 200 komentar file lama dilabeli |
| Kam, 3 Des | Model terpasang di aplikasi; tabel hasil evaluasi lengkap |
| Jum, 4 Des | Uji pengguna selesai; aplikasi final |
| Sab, 5 Des | Laporan, slide, video selesai |
| Min, 6 Des | Cadangan dan pengumpulan ke kelas.usu.ac.id |

Tidak ada sesi progres terpisah; rekap laporan harian kelompok di grup menjadi bukti progres.

**Luaran yang dikumpulkan:** kode sumber + README + contoh masukan-keluaran, aplikasi Streamlit, laporan, slide, video presentasi.

---

## 14. Dokumentasi progres dan kontribusi

Panduan meminta laporan memuat tahapan, target, hasil, umpan balik, perbaikan, bukti kontribusi tiap anggota, refleksi, dan foto diskusi. Semua itu dikumpulkan **sejak minggu 1**, bukan disusun di akhir.

**Log progres mingguan** (satu baris per minggu, di dokumen bersama):

| Minggu | Target | Hasil yang dicapai | Kendala | Umpan balik diterima | Perbaikan yang dilakukan |
| --- | --- | --- | --- | --- | --- |
| 1 | | | | | |
| 2 | | | | | |

**Log revisi:** setiap masukan dari dosen, teman sejawat, atau uji pengguna dicatat: siapa yang memberi, isinya, keputusan kelompok, dan bagian yang diubah.

**Bukti kontribusi tiap anggota:**

- Commit Git atas nama masing-masing (kode, notebook, README).
- File pelabelan per pelabel (sebelum adjudikasi), sebagai bukti kerja pelabelan.
- Notulen singkat setiap diskusi: tanggal, yang hadir, keputusan.
- Bagian laporan dan slide yang dikerjakan masing-masing.

**Foto kegiatan diskusi:** ambil foto setiap pertemuan kelompok, **mulai dari diskusi rancangan ini**, simpan di folder bersama dengan nama berisi tanggal.

**Refleksi akhir:** apa yang berjalan baik dan apa yang perlu diperbaiki dalam kerja kelompok, ditulis bersama di akhir proyek.

---

## 15. Hal yang masih terbuka

- Tanggal laporan progres minggu ke-14 dan presentasi UAS.
- Siapa 2 pelabel dan anggota ketiga untuk adjudikasi (dibahas saat pembagian tugas).
- Ambang "keyakinan rendah" di aplikasi (awal 0,6; ditetapkan setelah melihat hasil validasi).
- Siapa 2–3 penguji di luar kelompok untuk uji kebutuhan pengguna (bagian 8.4).
- Memberi tahu dosen saat approval bahwa data berasal dari feedback internal IKLC, dan bahwa ketua IKLC adalah anggota kelompok sekaligus aslab yang dinilai.

---

## 16. Referensi kandidat (cek DOI dan status Scopus sebelum dipakai di laporan)

**Pendukung masalah (analisis sentimen feedback mahasiswa di Indonesia):**

- *Lexicon-Based Sentiment Analysis of Indonesian Language Student Feedback Evaluation* (2021). Indonesian Journal on Computing (Indo-JC), Telkom University. [Link](https://socjs.telkomuniversity.ac.id/ojs/index.php/indojc/article/view/408). Analisis sentimen feedback mahasiswa untuk dosen dengan kamus InSet; relevan untuk latar belakang dan baseline.
- Studi aspect-based sentiment analysis terhadap 10.000 ulasan mahasiswa universitas di Indonesia (2025). *Applied Sciences*, 15(1), 172 (MDPI). [Link](https://www.mdpi.com/2076-3417/15/1/172). Penulis dan judul lengkap dicek di halaman tersebut; paper ini juga menyebut minimnya dataset publik ulasan mahasiswa berbahasa Indonesia, yang memperkuat nilai data primer kita.

**Metode dan evaluasi:**

- Koto, F., Lau, J. H., & Baldwin, T. (2021). IndoBERTweet: A pretrained language model for Indonesian Twitter with effective domain-specific vocabulary initialization. *Proceedings of EMNLP 2021*.
- Koto, F., & Rahmaningtyas, G. Y. (2017). InSet lexicon: Evaluation of a word list for Indonesian sentiment analysis in microblogs. *International Conference on Asian Language Processing (IALP)*.
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT 2019*.
- Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46.
- Brooke, J. (1996). SUS: A "quick and dirty" usability scale. Dalam *Usability Evaluation in Industry*. Taylor & Francis.
