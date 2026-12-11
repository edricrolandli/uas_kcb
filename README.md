# uas_kcb

Repositori berisi kode UAS mata kuliah Kecerdasan Buatan. Kami membuat aplikasi yang mengelompokkan feedback praktikan untuk asisten laboratorium IKLC ke dalam tiga kelas sentimen, yaitu positif, netral, dan negatif. Modelnya adalah IndoBERTweet yang kami *fine-tune* dengan komentar hasil pelabelan kami sendiri, lalu hasilnya ditampilkan melalui aplikasi Streamlit.

## Yang perlu disiapkan

- Python 3.13 (sudah dicoba di 3.13.4)
- Git
- Koneksi internet saat pertama kali menjalankan aplikasi, karena model (sekitar 440 MB) dan kamus InSet diunduh otomatis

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

Unduhan terbesar adalah `torch`. Di Linux x86_64 dengan Python 3.13, `requirements.txt` langsung memasang `torch` versi CPU, karena versi bawaan di Linux ikut menarik paket CUDA yang ukurannya beberapa GB. Aplikasi ini hanya menjalankan prediksi, jadi versi CPU sudah cukup.

## Menjalankan aplikasi

```bash
streamlit run app.py
```

Setelah perintah itu dijalankan, aplikasi terbuka di browser pada alamat http://localhost:8501, dan jika browser tidak terbuka sendiri, salin alamat itu ke browser. Terminal harus tetap terbuka selama aplikasi dipakai, dan aplikasi dihentikan dengan Ctrl+C.

Untuk mencoba tanpa data asli, unggah `data/sample_feedback_anonymized.csv` di halaman Ringkasan. Berkas ini berisi 30 komentar yang nama aslabnya sudah diganti kode.

## Model

Model hasil *fine-tuning* tidak disimpan di repositori karena ukurannya sekitar 440 MB. Model ini kami simpan di Hugging Face Hub, di [edricrolandli/indobertweet-feedback-aslab](https://huggingface.co/edricrolandli/indobertweet-feedback-aslab). Saat aplikasi pertama kali dijalankan, model diunduh otomatis dari sana lalu disimpan di cache Hugging Face, jadi unduhan berikutnya tidak perlu diulang. Versi model dikunci ke satu commit lewat `KCB_MODEL_REVISION` di `src/predict.py`, supaya hasilnya tidak berubah walaupun repo model diperbarui.

Model juga bisa dipasang manual tanpa internet. Unduh isi folder `03_model/indobertweet_final/` dari Google Drive kelompok, lalu letakkan di dalam repositori dengan susunan berikut. Jika folder ini ada, aplikasi memakainya dan tidak mengunduh dari Hugging Face.

```
models/indobertweet_final/
├── config.json
├── kcb_config.json
├── model.safetensors
├── tokenizer.json
└── tokenizer_config.json
```

Jika model disimpan di folder lain, arahkan aplikasi ke folder itu lewat variabel lingkungan `KCB_MODEL_DIR`. Jika model tidak ada di folder dan juga gagal diunduh, aplikasi memakai kamus InSet sebagai pengganti dan halaman aplikasi menampilkan keterangan bahwa hasilnya berasal dari kamus. Untuk sengaja memakai kamus InSet, isi variabel lingkungan `KCB_MODEL_REPO` dengan `none`.

## Menjalankan secara online

Aplikasi ini bisa dipasang di Streamlit Community Cloud, sehingga cukup dibuka lewat browser tanpa instalasi apa pun. Caranya:

1. Masuk ke https://share.streamlit.io dengan akun GitHub yang punya akses ke repositori ini.
2. Pilih **Create app**, lalu pilih "Deploy a public app from GitHub".
3. Isi repositori `edricrolandli/uas_kcb`, branch `main`, dan main file path `app.py`.
4. Buka **Advanced settings**, lalu pilih Python 3.13.
5. Klik **Deploy**.

Tidak perlu mengisi Secrets, karena repo model di Hugging Face bersifat publik. Pemasangan pertama memakan waktu beberapa menit, dan saat aplikasi pertama kali dibuka model diunduh dulu. Aplikasi di Community Cloud akan tidur jika lama tidak dibuka, jadi buka tautannya beberapa menit sebelum dipakai untuk demo.

File yang diunggah lewat aplikasi online diproses di server Streamlit. Aplikasi tidak menyimpan file itu, tetapi tetap pertimbangkan hal ini sebelum mengunggah data asli yang memuat nama aslab.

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
