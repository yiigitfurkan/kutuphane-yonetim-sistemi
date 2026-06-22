# Kütüphane Yönetim Sistemi

Bu proje, Python ve SQLite kullanılarak geliştirilmiş, kitap, üye ve ödünç alma işlemlerini takip etmenizi sağlayan bir Kütüphane Yönetim Sistemidir. CLI (Komut Satırı Arayüzü) üzerinden yönetilebilir.

## Özellikler

- **Kitap İşlemleri:** Kitap ekleme, silme ve listeleme (arama destekli). Adet takibi ile stok kontrolü.
- **Üye İşlemleri:** Üye ekleme, silme ve listeleme (arama destekli).
- **Ödünç Alma İşlemleri:** Üyelere kitap ödünç verme, iade alma ve güncel/geçmiş işlemleri listeleme.
- **İstatistikler:** Sistemdeki toplam kitap, üye, aktif ve geciken ödünç işlemlerinin takibi.
- **Veritabanı:** SQLite kullanımı sayesinde kurulum gerektirmez.

## Kurulum

1. Depoyu klonlayın:
   ```bash
   git clone https://github.com/yiigitfurkan/kutuphane-yonetim-sistemi
   cd kutuphane-yonetim-sistemi
   ```

2. Sanal ortam oluşturun:
   ```bash
   python -m venv venv
   ```

3. Sanal ortamı aktif edin:
   ```bash
   source venv/bin/activate
   ```

4. Gereksinimleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## Kullanım

Sistemi komut satırı üzerinden `cli.py` dosyasını çalıştırarak kullanabilirsiniz. Uygulama ilk çalıştığında `kutuphane.db` adlı veritabanını otomatik oluşturur.

### Komutlar

**Kitap İşlemleri:**
```bash
py cli.py kitap ekle --isbn "Kitap ISBN" --baslik "Kitap Adı" --yazar "Kitap Yazarı" --adet 5
py cli.py kitap listele
py cli.py kitap sil --id 1
```

**Üye İşlemleri:**
```bash
py cli.py uye ekle --uye_no "Üye No" --ad "Üye Adı" --soyad "Üye Soyadı"
py cli.py uye listele
py cli.py uye sil --id 1
```

**Ödünç Alma İşlemleri:**
```bash
py cli.py odunc ver --kitap_id 1 --uye_id 1
py cli.py odunc listele --filtre aktif
py cli.py odunc iade --islem_id 1
```

**Sistem İstatistikleri:**
```bash
py cli.py istatistik
```

## Testler

Projeyle birlikte gelen birim testleri (unit tests) çalıştırmak için:
```bash
py -m unittest test_app.py
```
Testler `test_kutuphane.db` adında geçici bir veritabanı kullanır ve mevcut verilerinizi etkilemez.

## Teknolojiler

- Python 3
- SQLite (Dahili kütüphane - `sqlite3`)
- `argparse` (CLI için)
- `unittest` (Testler için)
