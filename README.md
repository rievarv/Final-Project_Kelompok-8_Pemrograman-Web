Dashboard interaktif untuk mengeksplorasi populasi kendaraan listrik di negara bagian Washington, AS: jumlahnya, tipenya, produsennya, dan sebarannya per wilayah.

🔗 **Live Demo:** https://final-projectkelompok-8pemrograman-web-ev-dashboard.streamlit.app/

### Sumber Data
- Dataset: *Electric Vehicle Population Data* (Washington State Department of Licensing) — [isi tautan sumber]
- Jumlah data: 135.038 baris, 17 kolom
- Pembersihan: menghapus duplikat, mengubah kolom numerik ke angka, dan mengisi nilai kategori yang kosong dengan "Unknown"

### Fitur
- **4 kartu KPI:** Total Vehicles, BEV Percentage, Average Range, Top Manufacturer
- **4 grafik interaktif:** tren populasi per tahun model, distribusi tipe kendaraan, 10 produsen teratas, 10 county teratas
- **4 filter:** Model Year, County, Manufacturer, Vehicle Type
- Ringkasan insight otomatis dan tombol unduh data hasil filter

### Insight Utama
- Sekitar 76,9% kendaraan adalah Battery Electric Vehicle (BEV).
- Tesla merupakan produsen dengan jumlah kendaraan terbanyak.
- Populasi kendaraan listrik naik tajam pada tahun model terbaru.

### Teknologi
Python, Pandas, Streamlit, Plotly, HTML/CSS

### Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
