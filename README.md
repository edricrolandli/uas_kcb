# uas_kcb

Repositori ini berisi kode tugas besar mata kuliah Kecerdasan Buatan (ILK3107). Kami membuat aplikasi yang mengelompokkan masukan praktikan untuk asisten laboratorium IKLC ke dalam tiga kelas sentimen, yaitu positif, netral, dan negatif. Modelnya adalah IndoBERTweet yang kami *fine-tune* dengan komentar hasil pelabelan kami sendiri, lalu hasilnya ditampilkan melalui aplikasi Streamlit.

## Struktur repositori

| Folder atau berkas | Isi |
| --- | --- |
| `app.py` | Aplikasi Streamlit |
| `src/` | Pembersihan teks, baseline kamus InSet, dan fungsi prediksi |
| `notebooks/` | Notebook eksplorasi data, *fine-tuning*, dan pengujian model |
| `data/` | Contoh data yang nama aslabnya sudah disamarkan |
| `models/` | Tempat model hasil *fine-tuning*, tidak disertakan di repositori |
| `docs/` | Rancangan, desain antarmuka, dan pedoman pelabelan |

## Menjalankan aplikasi

```bash
pip install -r requirements.txt
streamlit run app.py
```

Model hasil *fine-tuning* belum tersedia, jadi tautan unduhannya akan kami tambahkan setelah pelatihan selesai.

## Data

Data feedback asli tidak kami sertakan karena memuat nama aslab dan pendapat praktikan. Repositori ini hanya memuat contoh data yang nama aslabnya sudah diganti kode.
