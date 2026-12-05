# uas_kcb

Repositori berisi kode UAS mata kuliah Kecerdasan Buatan. Kami membuat aplikasi yang mengelompokkan feedback praktikan untuk asisten laboratorium IKLC ke dalam tiga kelas sentimen, yaitu positif, netral, dan negatif. Modelnya adalah IndoBERTweet yang kami *fine-tune* dengan komentar hasil pelabelan kami sendiri, lalu hasilnya ditampilkan melalui aplikasi Streamlit.

## Yang perlu disiapkan

- Python 3.13 (sudah dicoba di 3.13.4)
- Git
- Koneksi internet saat pertama kali menjalankan aplikasi, karena kamus InSet diunduh otomatis

## Instalasi

Clone repositori, lalu masuk ke foldernya.

```bash
git clone https://github.com/edricrolandli/uas_kcb.git
cd uas_kcb
```

Buat virtual environment dan aktifkan.

```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# macOS atau Linux
python3 -m venv .venv
source .venv/bin/activate
```

Kalau PowerShell menolak menjalankan `Activate.ps1`, jalankan dulu `Set-ExecutionPolicy -Scope Process Bypass`, lalu ulangi perintah aktivasinya.

Pasang paket yang dibutuhkan. Versi setiap paket sudah dikunci di `requirements.txt` supaya hasilnya sama di semua laptop.

```bash
pip install -r requirements.txt
```

Unduhan terbesar adalah `torch`, karena di Linux pip memasang versi CUDA yang ukurannya beberapa GB. Jika komputernya tidak punya GPU NVIDIA, pasang versi CPU lebih dulu:

```bash
pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

## Menjalankan aplikasi

```bash
streamlit run app.py
```

Setelah perintah itu dijalankan, aplikasi terbuka di browser pada alamat http://localhost:8501, dan jika browser tidak terbuka sendiri, salin alamat itu ke browser. Terminal harus tetap terbuka selama aplikasi dipakai, dan aplikasi dihentikan dengan Ctrl+C.

Untuk mencoba tanpa data asli, unggah `data/sample_feedback_anonymized.csv` di halaman Ringkasan. Berkas ini berisi 30 komentar yang nama aslabnya sudah diganti kode.

## Model

Model hasil *fine-tuning* tidak disimpan di repositori karena ukurannya sekitar 440 MB. Unduh isi folder `03_model/indobertweet_final/` dari Google Drive kelompok, lalu letakkan di dalam repositori dengan susunan berikut.

```
models/indobertweet_final/
├── config.json
├── kcb_config.json
├── model.safetensors
├── tokenizer.json
└── tokenizer_config.json
```

Jika model disimpan di folder lain, arahkan aplikasi ke folder itu lewat variabel lingkungan `KCB_MODEL_DIR`. Selama model belum ada, aplikasi memakai kamus InSet sebagai pengganti dan halaman aplikasi menampilkan keterangan bahwa hasilnya berasal dari kamus.

## Isi repositori

| Folder atau berkas | Isi |
| --- | --- |
| `app.py`, `views/` | Aplikasi Streamlit: halaman Ringkasan dan Cek komentar |
| `src/preprocess.py`, `src/slang_dict.py` | Pembersihan teks, penyamaran nama aslab, dan kamus slang |
| `src/inset_baseline.py` | Pembanding berbasis kamus InSet |
| `src/predict.py` | Prediksi dengan model IndoBERTweet |
| `notebooks/` | Notebook Colab untuk EDA, *fine-tuning*, dan uji lintas semester |
| `data/` | Contoh data yang sudah disamarkan |
| `models/` | Tempat model hasil *fine-tuning* (tidak ikut di repositori) |

## Data

Repositori ini hanya memuat contoh data dengan nama aslab yang sudah diganti kode. Data asli tidak disertakan karena memuat nama aslab dan pendapat praktikan.

## Kamus InSet

Pembanding tanpa *training* memakai kamus InSet dari https://github.com/fajri91/InSet (Koto dan Rahmaningtyas, 2017). Repositori aslinya tidak mencantumkan lisensi, jadi kamus itu tidak kami simpan di sini. Kamus diunduh saat aplikasi pertama kali dijalankan ke folder `data/inset/`, dari commit yang sudah dikunci, dan isinya dicek dengan checksum.
