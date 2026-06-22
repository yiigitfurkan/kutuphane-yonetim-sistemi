"""
Kütüphane Yönetim Sistemi - Veritabanı Modülü
SQLite veritabanı bağlantısı ve tablo oluşturma işlemleri.
"""

import sqlite3
import os

DB_NAME = "kutuphane.db"


def get_connection(db_name=None):
    """SQLite veritabanına bağlantı oluşturur."""
    if db_name is None:
        db_name = DB_NAME
    conn = sqlite3.connect(db_name)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database(db_name=None):
    """Veritabanı tablolarını oluşturur."""
    conn = get_connection(db_name)
    cursor = conn.cursor()

    # Kitaplar tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kitaplar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isbn TEXT UNIQUE NOT NULL,
            baslik TEXT NOT NULL,
            yazar TEXT NOT NULL,
            yayinevi TEXT,
            yayin_yili INTEGER,
            kategori TEXT,
            adet INTEGER DEFAULT 1,
            mevcut_adet INTEGER DEFAULT 1,
            eklenme_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Üyeler tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS uyeler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uye_no TEXT UNIQUE NOT NULL,
            ad TEXT NOT NULL,
            soyad TEXT NOT NULL,
            email TEXT,
            telefon TEXT,
            adres TEXT,
            kayit_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            aktif INTEGER DEFAULT 1
        )
    """)

    # Ödünç alma tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS odunc_islemleri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kitap_id INTEGER NOT NULL,
            uye_id INTEGER NOT NULL,
            odunc_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            iade_tarihi TIMESTAMP,
            son_iade_tarihi TIMESTAMP NOT NULL,
            durum TEXT DEFAULT 'odunc_alindi',
            FOREIGN KEY (kitap_id) REFERENCES kitaplar(id),
            FOREIGN KEY (uye_id) REFERENCES uyeler(id)
        )
    """)

    conn.commit()
    conn.close()


def drop_all_tables(db_name=None):
    """Tüm tabloları siler (test amaçlı)."""
    conn = get_connection(db_name)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS odunc_islemleri")
    cursor.execute("DROP TABLE IF EXISTS uyeler")
    cursor.execute("DROP TABLE IF EXISTS kitaplar")
    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
    print("Veritabanı başarıyla oluşturuldu.")
