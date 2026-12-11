# Testler

Sorumlu (çalıştırıcı): Rol C — Şükran Sueda Öztop

Her üye **2 test** yazar (en az 6 test). Her test için iki dosya:

```
tests/<ad>.txt        program
tests/<ad>.expected   ELLE hesaplanmış beklenen çıktı
```

| Test dosyası | Yazan | Konu | Kenar durum |
|---|---|---|---|
| | Rol A | Bellek, veri, çıktı (D/E/F) | |
| | Rol A | Hatalı dosya / yükleyici | |
| | Rol B | Döngü ve atlama | |
| | Rol B | İkiye tümleyen taşma | |
| | Rol C | Kayan nokta toplama + kesme | |
| | Rol C | FLOAT OVERFLOW / alt taşma | |

> Beklenen çıktıları simülatörü çalıştırarak veya YZ'ye sorarak ELDE ETMEYİN (Kırmızı düzey).
> Elle hesaplama kâğıtlarınızın fotoğrafını saklayın — sözlü kontrolde işe yarar.

Çalıştırıcı (`run_tests.py`): her `.txt` dosyasını simülatörde çalıştırıp çıktıyı
`.expected` ile karşılaştırmalı ve GEÇTİ/KALDI özetini yazdırmalı.
