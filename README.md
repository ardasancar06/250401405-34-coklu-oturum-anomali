# Proje 34: Çoklu Oturum Anomali Tespitçisi

## Amaç

Aynı kullanıcı adına ait başarılı girişleri inceleyip 5 dakika içinde farklı IP adresleri görüldüğünde şüpheli oturum bulgusu üretmek.

## Tasarım

- Girdi, program içinde bulunan yapay log satırlarından oluşur.
- Her satırda UTC zaman damgası, kullanıcı adı, IPv4/IPv6 adresi ve `SUCCESS`/`FAIL` sonucu bulunur.
- Yalnızca başarılı girişler karşılaştırılır; 300 saniye sınırı dahildir.
- JSON raporu bulguları, severity ve öneri alanlarını içerir.

## Öğrenciye göre test verisi

Örnek kullanıcı adlarında `_05` kullanılmıştır. `05`, öğrenci numarası 250401405'in son iki hanesidir. Test IP'lerinde de `10.5.5.x` özel ağ aralığı kullanılır.

## Çalıştırma

```bash
python3 250401405_34.py
```

Program `250401405_34_cikti.json` dosyasını kendi klasöründe oluşturur. Python 3 standart kütüphaneleri dışında paket gerekmez.

## Örnek rapor

Çıktıda `arda_05` için iki IP'li bir `Medium` bulgu, `ece_05` için önce iki IP'li `Medium` ve üçüncü IP geldikten sonra `High` bulgu bulunur. `deniz_05` kayıtlarında farklı IP'li başarılı girişler 5 dakikadan fazla aralıklı olduğundan bulgu oluşmaz. Geçersiz `.999` adresi ayrı hata olarak raporlanır.

## Yerel kapsam

Kod yalnızca içine yazılmış yapay logları işler. Dış ağa bağlanmaz ve sistem taraması yapmaz.
