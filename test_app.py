import unittest
import os
from database import initialize_database, drop_all_tables, DB_NAME
from models import (
    kitap_ekle, kitap_sil, kitap_listele,
    uye_ekle, uye_sil, uye_listele,
    odunc_ver, kitap_iade, odunc_listele
)

TEST_DB = "test_kutuphane.db"

class TestKutuphaneSistemi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Test veritabanını başlat
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
        initialize_database(TEST_DB)

    @classmethod
    def tearDownClass(cls):
        # Test sonrası temizlik
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    def setUp(self):
        # Her testten önce tabloları temizleyip yeniden oluştur
        drop_all_tables(TEST_DB)
        initialize_database(TEST_DB)

    def test_kitap_ekle_ve_listele(self):
        kitap_id = kitap_ekle("123", "Test Kitap", "Test Yazar", adet=2, db_name=TEST_DB)
        self.assertIsNotNone(kitap_id)
        
        kitaplar = kitap_listele(db_name=TEST_DB)
        self.assertEqual(len(kitaplar), 1)
        self.assertEqual(kitaplar[0]["baslik"], "Test Kitap")
        self.assertEqual(kitaplar[0]["mevcut_adet"], 2)

    def test_uye_ekle_ve_listele(self):
        uye_id = uye_ekle("U1", "Test Ad", "Test Soyad", db_name=TEST_DB)
        self.assertIsNotNone(uye_id)
        
        uyeler = uye_listele(db_name=TEST_DB)
        self.assertEqual(len(uyeler), 1)
        self.assertEqual(uyeler[0]["ad"], "Test Ad")

    def test_odunc_ver_ve_iade(self):
        kitap_id = kitap_ekle("123", "Test Kitap", "Test Yazar", adet=1, db_name=TEST_DB)
        uye_id = uye_ekle("U1", "Test Ad", "Test Soyad", db_name=TEST_DB)
        
        # Ödünç Ver
        islem_id = odunc_ver(kitap_id, uye_id, db_name=TEST_DB)
        self.assertIsNotNone(islem_id)
        
        kitaplar = kitap_listele(db_name=TEST_DB)
        self.assertEqual(kitaplar[0]["mevcut_adet"], 0)
        
        # İade Et
        sonuc = kitap_iade(islem_id, db_name=TEST_DB)
        self.assertTrue(sonuc)
        
        kitaplar = kitap_listele(db_name=TEST_DB)
        self.assertEqual(kitaplar[0]["mevcut_adet"], 1)

if __name__ == "__main__":
    unittest.main()
