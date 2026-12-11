# Kesin Çıktı Biçimi (Vole_Expected_Output.mp4'ten aktarıldı)

T4 ölçütü: "tam olarak videodaki gibi". Programlar: `examples/` klasörü.
Videoda başlıklar sarı, hata satırları kırmızı renkte görünüyor; bu terminal renklendirmesi, metin aşağıdaki gibi.

## Örnek 1 — `python vole.py samples/sample1_add.txt --trace`
```
OUTPUT:
  12
TRACE:
  STEP PC IR    INSTRUCTION            EFFECT
     1 00 2005  LOAD R0 <- 05          R0=05
     2 02 2107  LOAD R1 <- 07          R1=07
     3 04 5201  ADD R2 <- R0 + R1      R2=0C
     4 06 3280  STORE [80] <- R2       [80]=0C
     5 08 F201  OUT R2 as signed       output: 12
     6 0A C000  HALT
FINAL STATE:
  HALT at PC=0A after 6 steps
  R0=05 R1=07 R2=0C R3=00 R4=00 R5=00 R6=00 R7=00
  R8=00 R9=00 RA=00 RB=00 RC=00 RD=00 RE=00 RF=00
  Changed memory: [80]=0C
```

## Örnek 2 — `python vole.py samples/sample2_output.txt` (trace yok)
Videodaki açıklama: 0.5 + 1.0 = 1.5 → 5C (0 101 1100) olarak saklanıyor; F6 işaretli bayt olarak -10.
```
OUTPUT:
  1.5
  5C
  H
  i
  -10
FINAL STATE:
  HALT at PC=16 after 12 steps
  R0=00 R1=48 R2=58 R3=5C R4=48 R5=69 R6=F6 R7=00
  R8=00 R9=00 RA=00 RB=00 RC=00 RD=00 RE=00 RF=00
  Changed memory: none
```

## Örnek 3 — `python vole.py samples/sample3_errors.txt`
Videodaki açıklama: her hatalı satır satır numarasıyla bildiriliyor, program çalıştırılmıyor, çökme yok.
```
LOAD ERRORS:
  Line 4: invalid hex value '04: 52G1'
  Line 5: missing ':' in '06 3280'
2 error(s) found. Program not run.
```

## Videodan çıkan kurallar
- Bölüm başlıkları: `OUTPUT:`, `TRACE:`, `FINAL STATE:`, `LOAD ERRORS:` — altındaki satırlar 2 boşluk girintili.
- `TRACE:` bölümü yalnızca `--trace` verilince var.
- Trace sütunları: adım numarası sağa yaslı; `PC` 2 hex basamak; `IR` 4 hex basamak; ters çevrilmiş komut sabit genişlikte bir sütun; sonra `EFFECT`. HALT satırında EFFECT boş.
- Durma satırı: `HALT at PC=XY after N steps` — PC, HALT komutunun kendi adresi (PC+2 değil).
- Yazmaçlar: 8'erli iki satır, `R0=05` biçiminde, büyük harf hex.
- Değişen bellek: `[80]=0C` biçiminde; hiç yoksa `none`.
- Yükleme hatası: satır numarası dosyadaki gerçek satır (yorum satırları da sayılıyor — örnek 3'te ilk satır yorum, `04: 52G1` 4. satır). Tırnak içindeki metin, yorumu atılmış ve boşlukları temizlenmiş satır.
- Hata sayısı satırı girintisiz: `N error(s) found. Program not run.`

## Kontrol edilecekler (ekran görüntüsünden okunduğu için)
- [ ] Trace'teki sütun aralıklarını videoyla tek tek karşılaştırın (boşluk sayıları görüntüden ölçüldü: komut sütunu 23 karakter genişliğinde görünüyor).
- [ ] Birden fazla değişen hücre olursa ayırıcı ne? (videoda örnek yok — hocaya sorun)
- [ ] ADD taşması, FLOAT OVERFLOW, INVALID INSTRUCTION, STEP LIMIT için videoda örnek yok — biçimi ekip olarak kararlaştırıp rapora yazın.
