import json
import os
import socket
from datetime import datetime, timedelta

PENCERE = timedelta(minutes=5)
ZAMAN_BICIMI = "%Y-%m-%dT%H:%M:%SZ"

def ip_duzenle(metin):
    aile = socket.AF_INET6 if ":" in metin else socket.AF_INET
    try:
        adres = socket.inet_pton(aile, metin)
    except (OSError, ValueError):
        raise ValueError("Geçersiz IP adresi") from None
    if aile == socket.AF_INET6 and adres.startswith(b"\x00" * 10 + b"\xff\xff"):
        return socket.inet_ntop(socket.AF_INET, adres[-4:])
    return socket.inet_ntop(aile, adres)


def satir_oku(satir):
    alanlar = satir.split()
    if len(alanlar) != 4:
        raise ValueError("Zaman, kullanıcı, IP ve sonuç bekleniyor")
    tarih, kullanici, ip, sonuc = alanlar
    try:
        zaman = datetime.strptime(tarih, ZAMAN_BICIMI)
        if zaman.strftime(ZAMAN_BICIMI) != tarih:
            raise ValueError
    except ValueError:
        raise ValueError("Geçersiz UTC zamanı") from None
    if sonuc not in ("SUCCESS", "FAIL"):
        raise ValueError("Sonuç SUCCESS veya FAIL olmalı")
    return zaman, kullanici, ip_duzenle(ip), sonuc


def kanit(zaman, ip, satir):
    return {"zaman": zaman.strftime(ZAMAN_BICIMI), "ip": ip, "satir": satir}


def bulgulari_bul(girisler):
    gecmis = {}
    bulgular = []
    for zaman, kullanici, ip, satir in sorted(girisler, key=lambda giris: giris[0]):
        son_girisler = gecmis.setdefault(kullanici, {})
        for adres in list(son_girisler):
            eski_zaman = son_girisler[adres][0]
            if zaman - eski_zaman > PENCERE:
                del son_girisler[adres]

        son_girisler[ip] = (zaman, satir)
        if len(son_girisler) < 2:
            continue

        diger_ipler = [adres for adres in son_girisler if adres != ip]
        onceki_ip = max(diger_ipler, key=son_girisler.get)
        onceki_zaman, onceki_satir = son_girisler[onceki_ip]
        bulgular.append({
            "tur": "Şüpheli eşzamanlı oturum",
            "kullanici": kullanici,
            "onceki": kanit(onceki_zaman, onceki_ip, onceki_satir),
            "yeni": kanit(zaman, ip, satir),
            "fark_saniye": int((zaman - onceki_zaman).total_seconds()),
            "farkli_ip_sayisi": len(son_girisler),
            "severity": "High" if len(son_girisler) >= 3 else "Medium",
            "öneri": "Girişleri kullanıcıyla doğrula. VPN veya ağ geçişi olup olmadığını ve oturumların kapanış saatlerini kontrol et."
        })
    return bulgular


def analiz_et(metin):
    girisler = []
    hatalar = []
    basarisiz = 0
    for numara, satir in enumerate(metin.splitlines(), start=1):
        if not satir.strip():
            continue
        try:
            zaman, kullanici, ip, sonuc = satir_oku(satir)
        except ValueError as hata:
            hatalar.append({"satir": numara, "neden": str(hata)})
            continue
        if sonuc == "FAIL":
            basarisiz += 1
        else:
            girisler.append((zaman, kullanici, ip, numara))

    bulgular = bulgulari_bul(girisler)
    return {
        "pencere_saniye": int(PENCERE.total_seconds()),
        "ozet": {
            "toplam": len(girisler) + basarisiz + len(hatalar),
            "basarili": len(girisler),
            "basarisiz": basarisiz,
            "gecersiz": len(hatalar),
            "bulgu": len(bulgular)
        },
        "bulgular": bulgular,
        "gecersiz_satirlar": hatalar
    }


ORNEK_LOG = """2026-12-20T10:00:00Z arda_05 10.5.5.11 SUCCESS
2026-12-20T10:01:00Z deniz_05 10.5.5.31 SUCCESS
2026-12-20T10:03:00Z arda_05 10.5.5.19 FAIL
2026-12-20T10:05:00Z arda_05 10.5.5.22 SUCCESS
2026-12-20T10:10:02Z arda_05 10.5.5.33 SUCCESS
2026-12-20T10:11:00Z ece_05 10.5.5.41 SUCCESS
2026-12-20T10:12:00Z ece_05 10.5.5.41 SUCCESS
2026-12-20T10:14:00Z ece_05 10.5.5.52 SUCCESS
2026-12-20T10:15:00Z ece_05 10.5.5.53 SUCCESS
2026-12-20T10:15:00Z deniz_05 10.5.5.31 SUCCESS
2026-12-20T10:16:00Z deniz_05 10.5.5.999 SUCCESS"""


if __name__ == "__main__":
    rapor = analiz_et(ORNEK_LOG)
    dosya = os.path.join(os.path.dirname(__file__), "250401405_34_cikti.json")

    with open(dosya, "w", encoding="utf-8") as cikti:
        json.dump(rapor, cikti, ensure_ascii=False, indent=2)
        cikti.write("\n")

    print("Şüpheli oturum sayısı:", rapor["ozet"]["bulgu"])
    for bulgu in rapor["bulgular"]:
        print(bulgu["kullanici"], bulgu["fark_saniye"], "saniye", bulgu["severity"])
    print("Geçersiz satır sayısı:", rapor["ozet"]["gecersiz"])
    print("Rapor kaydedildi:", dosya)
