# TODO List Mahasiswa

Aplikasi TODO list sederhana untuk mahasiswa. Dapat diakses dari perangkat lain di jaringan lokal dengan menjalankan server Flask.

## Fitur
- Tambah tugas baru
- Tandai tugas selesai / belum selesai
- Hapus tugas
- Tersimpan di database SQLite
- Halaman web responsif untuk ponsel dan desktop

## Cara menjalankan
1. Buka terminal di folder `todo_app`
2. Install dependensi:

```bash
python -m pip install -r requirements.txt
```

3. Jalankan server:

```bash
python app.py
```

4. Akses di browser:
- `http://127.0.0.1:5000` pada komputer lokal
- `http://<ip-lokal-anda>:5000` pada perangkat lain di jaringan yang sama

## Akses dari HP
Setelah server berjalan, buka browser HP dan pergi ke:

- `http://192.168.1.146:5000`

Jika alamat ini tidak bekerja, periksa alamat IP komputer Anda dengan `ipconfig` atau `ip a`, lalu gunakan format:

- `http://<alamat-ip-komputer>:5000`

## Catatan
Jika perangkat lain ingin mengakses, pastikan firewall Windows memperbolehkan port `5000` dan keduanya berada dalam jaringan yang sama.
