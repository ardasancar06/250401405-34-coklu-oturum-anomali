# Proje 34: Çoklu Oturum Anomali Tespitçisi

## Amaç

Aynı kullanıcı adına ait başarılı girişleri inceleyip 5 dakika içinde farklı IP adresleri görüldüğünde şüpheli oturum bulgusu üretmek.

## Tasarım

- Girdi, program içinde bulunan yapay log satırlarından oluşur.
- Her satırda UTC zaman damgası, kullanıcı adı, IPv4/IPv6 adresi ve `SUCCESS`/`FAIL` sonucu bulunur.
- Yalnızca başarılı girişler karşılaştırılır; 300 saniye sınırı dahildir.
- JSON raporu bulguları, severity ve öneri alanlarını içerir.
