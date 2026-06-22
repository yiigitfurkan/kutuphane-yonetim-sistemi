import argparse
import sys
from models import (
    kitap_ekle, kitap_listele, kitap_sil,
    uye_ekle, uye_listele, uye_sil,
    odunc_ver, kitap_iade, odunc_listele,
    istatistikleri_getir
)
from database import initialize_database

def print_table(data, keys):
    if not data:
        print("Kayıt bulunamadı.")
        return
    
    # Calculate column widths
    widths = {key: max(len(str(item.get(key, ''))) for item in data) for key in keys}
    widths = {key: max(width, len(key)) for key, width in widths.items()}
    
    # Print header
    header = " | ".join(key.ljust(widths[key]) for key in keys)
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    
    # Print rows
    for item in data:
        row = " | ".join(str(item.get(key, '')).ljust(widths[key]) for key in keys)
        print(row)
    print("-" * len(header))

def main():
    parser = argparse.ArgumentParser(description="Kütüphane Yönetim Sistemi CLI")
    subparsers = parser.add_subparsers(dest="komut", help="Alt komutlar")

    # Kitap komutları
    parser_kitap = subparsers.add_parser("kitap", help="Kitap işlemleri")
    kitap_sub = parser_kitap.add_subparsers(dest="islem", help="Kitap işlemleri")
    
    k_ekle = kitap_sub.add_parser("ekle", help="Kitap ekle")
    k_ekle.add_argument("--isbn", required=True)
    k_ekle.add_argument("--baslik", required=True)
    k_ekle.add_argument("--yazar", required=True)
    k_ekle.add_argument("--adet", type=int, default=1)

    k_listele = kitap_sub.add_parser("listele", help="Kitapları listele")
    k_listele.add_argument("--arama", default="", help="Başlık, yazar, vb. arama")
    
    k_sil = kitap_sub.add_parser("sil", help="Kitap sil")
    k_sil.add_argument("--id", type=int, required=True)

    # Üye komutları
    parser_uye = subparsers.add_parser("uye", help="Üye işlemleri")
    uye_sub = parser_uye.add_subparsers(dest="islem", help="Üye işlemleri")
    
    u_ekle = uye_sub.add_parser("ekle", help="Üye ekle")
    u_ekle.add_argument("--uye_no", required=True)
    u_ekle.add_argument("--ad", required=True)
    u_ekle.add_argument("--soyad", required=True)

    u_listele = uye_sub.add_parser("listele", help="Üyeleri listele")
    u_listele.add_argument("--arama", default="", help="Ad, soyad, vb. arama")
    
    u_sil = uye_sub.add_parser("sil", help="Üye sil")
    u_sil.add_argument("--id", type=int, required=True)

    # Ödünç komutları
    parser_odunc = subparsers.add_parser("odunc", help="Ödünç işlemleri")
    odunc_sub = parser_odunc.add_subparsers(dest="islem", help="Ödünç işlemleri")
    
    o_ver = odunc_sub.add_parser("ver", help="Kitap ödünç ver")
    o_ver.add_argument("--kitap_id", type=int, required=True)
    o_ver.add_argument("--uye_id", type=int, required=True)

    o_iade = odunc_sub.add_parser("iade", help="Kitap iade al")
    o_iade.add_argument("--islem_id", type=int, required=True)

    o_listele = odunc_sub.add_parser("listele", help="Ödünç işlemlerini listele")
    o_listele.add_argument("--filtre", choices=["tumu", "aktif", "iade_edildi", "geciken"], default="tumu")
    o_listele.add_argument("--arama", default="", help="Arama yapın")

    # İstatistik komutları
    parser_istatistik = subparsers.add_parser("istatistik", help="Sistem istatistikleri")

    args = parser.parse_args()

    if not args.komut:
        parser.print_help()
        sys.exit(1)

    try:
        if args.komut == "kitap":
            if args.islem == "ekle":
                kid = kitap_ekle(args.isbn, args.baslik, args.yazar, adet=args.adet)
                print(f"Kitap eklendi. ID: {kid}")
            elif args.islem == "listele":
                kitaplar = kitap_listele(arama=args.arama)
                print_table(kitaplar, ["id", "isbn", "baslik", "yazar", "adet", "mevcut_adet"])
            elif args.islem == "sil":
                kitap_sil(args.id)
                print("Kitap silindi.")
        elif args.komut == "uye":
            if args.islem == "ekle":
                uid = uye_ekle(args.uye_no, args.ad, args.soyad)
                print(f"Üye eklendi. ID: {uid}")
            elif args.islem == "listele":
                uyeler = uye_listele(arama=args.arama)
                print_table(uyeler, ["id", "uye_no", "ad", "soyad", "aktif"])
            elif args.islem == "sil":
                uye_sil(args.id)
                print("Üye silindi.")
        elif args.komut == "odunc":
            if args.islem == "ver":
                oid = odunc_ver(args.kitap_id, args.uye_id)
                print(f"Kitap ödünç verildi. İşlem ID: {oid}")
            elif args.islem == "iade":
                kitap_iade(args.islem_id)
                print("Kitap iade alındı.")
            elif args.islem == "listele":
                islemler = odunc_listele(filtre=args.filtre, arama=args.arama)
                print_table(islemler, ["id", "kitap_adi", "uye_adi", "odunc_tarihi", "son_iade_tarihi", "durum"])
        elif args.komut == "istatistik":
            stats = istatistikleri_getir()
            print("--- Kütüphane İstatistikleri ---")
            for k, v in stats.items():
                k_isim = k.replace("_", " ").title()
                print(f"{k_isim}: {v}")
    except Exception as e:
        print(f"Hata: {e}")

if __name__ == "__main__":
    initialize_database()
    main()
