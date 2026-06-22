"""
Kütüphane Yönetim Sistemi - Model Katmanı (CRUD İşlemleri)
Kitap, Üye ve Ödünç alma işlemleri için veri erişim fonksiyonları.
"""

from database import get_connection
from datetime import datetime, timedelta


# ============================================================
#  KİTAP İŞLEMLERİ (CRUD)
# ============================================================

def kitap_ekle(isbn, baslik, yazar, yayinevi="", yayin_yili=None, kategori="", adet=1, db_name=None):
    """Yeni bir kitap ekler."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO kitaplar (isbn, baslik, yazar, yayinevi, yayin_yili, kategori, adet, mevcut_adet)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (isbn, baslik, yazar, yayinevi, yayin_yili, kategori, adet, adet))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def kitap_guncelle(kitap_id, isbn, baslik, yazar, yayinevi="", yayin_yili=None, kategori="", adet=1, db_name=None):
    """Mevcut bir kitabı günceller."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        # Mevcut kitap bilgilerini al
        cursor.execute("SELECT adet, mevcut_adet FROM kitaplar WHERE id = ?", (kitap_id,))
        row = cursor.fetchone()
        if row is None:
            raise ValueError(f"Kitap bulunamadı: ID={kitap_id}")

        eski_adet = row["adet"]
        eski_mevcut = row["mevcut_adet"]
        adet_farki = adet - eski_adet
        if eski_mevcut + adet_farki < 0:
            raise ValueError("Adet, şu an ödünçte olan kitap sayısından daha aza düşürülemez.")
        yeni_mevcut = eski_mevcut + adet_farki

        cursor.execute("""
            UPDATE kitaplar
            SET isbn = ?, baslik = ?, yazar = ?, yayinevi = ?, yayin_yili = ?,
                kategori = ?, adet = ?, mevcut_adet = ?
            WHERE id = ?
        """, (isbn, baslik, yazar, yayinevi, yayin_yili, kategori, adet, yeni_mevcut, kitap_id))
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def kitap_sil(kitap_id, db_name=None):
    """Bir kitabı siler."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        # Aktif ödünç var mı kontrol et
        cursor.execute("""
            SELECT COUNT(*) as sayi FROM odunc_islemleri
            WHERE kitap_id = ? AND durum = 'odunc_alindi'
        """, (kitap_id,))
        row = cursor.fetchone()
        if row["sayi"] > 0:
            raise ValueError("Bu kitap şu anda ödünç verilmiş durumda. Önce iade edilmelidir.")

        # Geçmiş ödünç alma kayıtlarını (iade edilmiş olanlar) sil
        cursor.execute("DELETE FROM odunc_islemleri WHERE kitap_id = ?", (kitap_id,))
        cursor.execute("DELETE FROM kitaplar WHERE id = ?", (kitap_id,))
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def kitap_listele(arama="", db_name=None):
    """Kitapları listeler. Arama parametresi ile filtreleme yapılabilir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    if arama:
        arama_param = f"%{arama}%"
        cursor.execute("""
            SELECT * FROM kitaplar
            WHERE baslik LIKE ? OR yazar LIKE ? OR isbn LIKE ? OR kategori LIKE ?
            ORDER BY baslik
        """, (arama_param, arama_param, arama_param, arama_param))
    else:
        cursor.execute("SELECT * FROM kitaplar ORDER BY baslik")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def kitap_getir(kitap_id, db_name=None):
    """ID ile kitap getirir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM kitaplar WHERE id = ?", (kitap_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


# ============================================================
#  ÜYE İŞLEMLERİ (CRUD)
# ============================================================

def uye_ekle(uye_no, ad, soyad, email="", telefon="", adres="", db_name=None):
    """Yeni bir üye ekler."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO uyeler (uye_no, ad, soyad, email, telefon, adres)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (uye_no, ad, soyad, email, telefon, adres))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def uye_guncelle(uye_id, uye_no, ad, soyad, email="", telefon="", adres="", db_name=None):
    """Mevcut bir üyeyi günceller."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE uyeler
            SET uye_no = ?, ad = ?, soyad = ?, email = ?, telefon = ?, adres = ?
            WHERE id = ?
        """, (uye_no, ad, soyad, email, telefon, adres, uye_id))
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def uye_sil(uye_id, db_name=None):
    """Bir üyeyi siler."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        # Aktif ödünç var mı kontrol et
        cursor.execute("""
            SELECT COUNT(*) as sayi FROM odunc_islemleri
            WHERE uye_id = ? AND durum = 'odunc_alindi'
        """, (uye_id,))
        row = cursor.fetchone()
        if row["sayi"] > 0:
            raise ValueError("Bu üyenin iade edilmemiş kitapları bulunmaktadır.")

        # Geçmiş ödünç alma kayıtlarını (iade edilmiş olanlar) sil
        cursor.execute("DELETE FROM odunc_islemleri WHERE uye_id = ?", (uye_id,))
        cursor.execute("DELETE FROM uyeler WHERE id = ?", (uye_id,))
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def uye_listele(arama="", db_name=None):
    """Üyeleri listeler. Arama parametresi ile filtreleme yapılabilir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    if arama:
        arama_param = f"%{arama}%"
        cursor.execute("""
            SELECT * FROM uyeler
            WHERE ad LIKE ? OR soyad LIKE ? OR uye_no LIKE ? OR email LIKE ?
            ORDER BY ad, soyad
        """, (arama_param, arama_param, arama_param, arama_param))
    else:
        cursor.execute("SELECT * FROM uyeler ORDER BY ad, soyad")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def uye_getir(uye_id, db_name=None):
    """ID ile üye getirir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM uyeler WHERE id = ?", (uye_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


# ============================================================
#  ÖDÜNÇ ALMA İŞLEMLERİ (CRUD)
# ============================================================

def odunc_ver(kitap_id, uye_id, gun_sayisi=15, db_name=None):
    """Bir kitabı bir üyeye ödünç verir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        # Kitap mevcut mu kontrol et
        cursor.execute("SELECT mevcut_adet FROM kitaplar WHERE id = ?", (kitap_id,))
        kitap = cursor.fetchone()
        if kitap is None:
            raise ValueError("Kitap bulunamadı.")
        if kitap["mevcut_adet"] <= 0:
            raise ValueError("Bu kitabın mevcut kopyası bulunmamaktadır.")

        # Üye aktif mi kontrol et
        cursor.execute("SELECT aktif FROM uyeler WHERE id = ?", (uye_id,))
        uye = cursor.fetchone()
        if uye is None:
            raise ValueError("Üye bulunamadı.")
        if not uye["aktif"]:
            raise ValueError("Bu üye aktif değildir.")

        # Aynı kitap zaten ödünç alınmış mı
        cursor.execute("""
            SELECT COUNT(*) as sayi FROM odunc_islemleri
            WHERE kitap_id = ? AND uye_id = ? AND durum = 'odunc_alindi'
        """, (kitap_id, uye_id))
        if cursor.fetchone()["sayi"] > 0:
            raise ValueError("Bu üye zaten bu kitabı ödünç almış durumda.")

        su_an = datetime.now()
        son_iade = su_an + timedelta(days=gun_sayisi)
        cursor.execute("""
            INSERT INTO odunc_islemleri (kitap_id, uye_id, odunc_tarihi, son_iade_tarihi, durum)
            VALUES (?, ?, ?, ?, 'odunc_alindi')
        """, (kitap_id, uye_id, su_an.strftime("%Y-%m-%d %H:%M:%S"), son_iade.strftime("%Y-%m-%d %H:%M:%S")))

        # Mevcut adeti azalt
        cursor.execute("""
            UPDATE kitaplar SET mevcut_adet = mevcut_adet - 1 WHERE id = ?
        """, (kitap_id,))

        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def kitap_iade(islem_id, db_name=None):
    """Ödünç alınmış bir kitabı iade eder."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT * FROM odunc_islemleri WHERE id = ? AND durum = 'odunc_alindi'
        """, (islem_id,))
        islem = cursor.fetchone()
        if islem is None:
            raise ValueError("Aktif ödünç işlemi bulunamadı.")

        cursor.execute("""
            UPDATE odunc_islemleri
            SET iade_tarihi = ?, durum = 'iade_edildi'
            WHERE id = ?
        """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), islem_id))

        # Mevcut adeti artır
        cursor.execute("""
            UPDATE kitaplar SET mevcut_adet = mevcut_adet + 1 WHERE id = ?
        """, (islem["kitap_id"],))

        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def odunc_islem_guncelle(islem_id, son_iade_tarihi, db_name=None):
    """Ödünç işleminin son iade tarihini günceller (süre uzatma)."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE odunc_islemleri
            SET son_iade_tarihi = ?
            WHERE id = ? AND durum = 'odunc_alindi'
        """, (son_iade_tarihi, islem_id))
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def odunc_islem_sil(islem_id, db_name=None):
    """Bir ödünç işlem kaydını siler (sadece iade edilmiş olanlar)."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT durum FROM odunc_islemleri WHERE id = ?", (islem_id,))
        islem = cursor.fetchone()
        if islem is None:
            raise ValueError("İşlem bulunamadı.")
        if islem["durum"] == "odunc_alindi":
            raise ValueError("Aktif ödünç işlemi silinemez. Önce iade yapılmalıdır.")

        cursor.execute("DELETE FROM odunc_islemleri WHERE id = ?", (islem_id,))
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def odunc_listele(filtre="tumu", arama="", db_name=None):
    """
    Ödünç işlemlerini listeler.
    filtre: 'tumu', 'aktif', 'iade_edildi', 'geciken'
    """
    conn = get_connection(db_name)
    cursor = conn.cursor()

    base_query = """
        SELECT oi.id, oi.kitap_id, oi.uye_id, oi.odunc_tarihi, oi.iade_tarihi,
               oi.son_iade_tarihi, oi.durum,
               k.baslik AS kitap_adi, k.isbn,
               u.ad || ' ' || u.soyad AS uye_adi, u.uye_no
        FROM odunc_islemleri oi
        JOIN kitaplar k ON oi.kitap_id = k.id
        JOIN uyeler u ON oi.uye_id = u.id
    """

    conditions = []
    params = []

    if filtre == "aktif":
        conditions.append("oi.durum = 'odunc_alindi'")
    elif filtre == "iade_edildi":
        conditions.append("oi.durum = 'iade_edildi'")
    elif filtre == "geciken":
        conditions.append("oi.durum = 'odunc_alindi' AND oi.son_iade_tarihi < datetime('now')")

    if arama:
        arama_param = f"%{arama}%"
        conditions.append("(k.baslik LIKE ? OR u.ad LIKE ? OR u.soyad LIKE ? OR u.uye_no LIKE ?)")
        params.extend([arama_param, arama_param, arama_param, arama_param])

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)

    base_query += " ORDER BY oi.odunc_tarihi DESC"

    cursor.execute(base_query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def odunc_getir(islem_id, db_name=None):
    """ID ile ödünç işlemi getirir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT oi.*, k.baslik AS kitap_adi, k.isbn,
               u.ad || ' ' || u.soyad AS uye_adi, u.uye_no
        FROM odunc_islemleri oi
        JOIN kitaplar k ON oi.kitap_id = k.id
        JOIN uyeler u ON oi.uye_id = u.id
        WHERE oi.id = ?
    """, (islem_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


# ============================================================
#  İSTATİSTİK FONKSİYONLARI
# ============================================================

def istatistikleri_getir(db_name=None):
    """Kütüphane istatistiklerini getirir."""
    conn = get_connection(db_name)
    cursor = conn.cursor()

    stats = {}

    cursor.execute("SELECT COUNT(*) as sayi FROM kitaplar")
    stats["toplam_kitap"] = cursor.fetchone()["sayi"]

    cursor.execute("SELECT COALESCE(SUM(adet), 0) as sayi FROM kitaplar")
    stats["toplam_kopya"] = cursor.fetchone()["sayi"]

    cursor.execute("SELECT COUNT(*) as sayi FROM uyeler WHERE aktif = 1")
    stats["toplam_uye"] = cursor.fetchone()["sayi"]

    cursor.execute("SELECT COUNT(*) as sayi FROM odunc_islemleri WHERE durum = 'odunc_alindi'")
    stats["aktif_odunc"] = cursor.fetchone()["sayi"]

    cursor.execute("""
        SELECT COUNT(*) as sayi FROM odunc_islemleri
        WHERE durum = 'odunc_alindi' AND son_iade_tarihi < datetime('now')
    """)
    stats["geciken_kitap"] = cursor.fetchone()["sayi"]

    cursor.execute("SELECT COUNT(*) as sayi FROM odunc_islemleri WHERE durum = 'iade_edildi'")
    stats["iade_edilen"] = cursor.fetchone()["sayi"]

    conn.close()
    return stats
