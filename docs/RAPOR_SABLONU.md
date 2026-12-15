# Vole Makinesi Simülatörü — Proje Raporu

BIL101 · 2026-2027 Güz · Ekip: Baran Kemal Kılıç, Oğuz Andıç, Şükran Sueda Öztop
(2–3 sayfa. Teknik içerik ekibe ait olmalı; YZ yalnızca dil/düzen için — Yeşil düzey.)

## 1. Ekip ve roller
| Rol | Üye | Dosyalar |
|---|---|---|
| A · Bellek ve yükleyici | Baran Kemal Kılıç | memory.py, vole.py |
| B · CPU çekirdeği | Oğuz Andıç | cpu.py |
| C · Kayan nokta ve test | Şükran Sueda Öztop | float8.py, tests/, run_tests.py |

## 2. Simülatör nasıl çalışır
### 2.1 Genel akış
(dosya okunur → belleğe yüklenir → getir–çöz–yürüt döngüsü → çıktı)

### 2.2 Bellek ve yükleyici (Rol A)
Bellek, `Memory` sınıfında 256 elemanlı bir Python listesi olarak tutulur; başlangıçta tüm hücreler 0'dır. `write()` fonksiyonu her değeri `& 0xFF` ile maskeler. Bu nedenle 255'ten büyük bir değer yazılırsa yalnızca son 8 bit kalır (ör. 256 → 0).

Değişen hücreleri bulmak için, yükleme bittikten sonra `take_snapshot()` belleğin bir kopyasını alır. Program bittiğinde `changed_cells()` her hücreyi bu kopyayla karşılaştırır; farklı olan hücreler FINAL STATE'teki "Changed memory" satırında listelenir.

Yükleyici (`load_program`) şu hatalı satırları yakalar:
- iki nokta (`:`) eksik
- hex olmayan karakter
- değer 2 ya da 4 haneli değil
- adres 2 haneli değil
- değer belleğe sığmıyor
- dosya açılamıyor ya da UTF-8 değil

Yükleyici ilk hatada durmaz: bütün hataları satır numaralarıyla toplar, hepsini `LOAD ERRORS:` başlığı altında yazar ve bu durumda program çalıştırılmaz.

### 2.3 CPU çekirdeği (Rol B)
- Komut döngüsü, PC'nin dönmesi, kendini değiştiren kod
- Ters çevirici ve trace

### 2.4 Kayan nokta (Rol C)
Simülatörde kayan nokta sayıları 8 bit ile gösterilir: 1 işaret biti, 3 üs biti ve 4 kesir biti. İşaret biti 0 olduğunda sayı pozitif, 1 olduğunda negatiftir. Üs alanı 4 fazlalık (excess-4) gösterimindedir; saklanan üs değerinden 4 çıkarılarak gerçek üs bulunur. Böylece gerçek üs −4 ile +3 arasında olabilir. Kesir alanı ikilik tabanda `0.mmmm` olarak yorumlanır. En büyük pozitif temsil edilebilir sayı `0.1111₂ × 2³ = 7,5` değeridir.

Toplama sırasında önce üsleri eşitlemek için küçük üslü sayının kesri sağa kaydırılır. Ardından işaretlere göre kesirler toplanır veya çıkarılır. Sonuç temsil biçimine uyacak şekilde normalleştirilir ve 4 bitlik kesir alanına sığmayan düşük anlamlı bitler yuvarlanmadan kesilir. Örneğin `2,5 + 0,125` işleminin tam sonucu `2,625` olsa da kesme nedeniyle sonuç `2,5` olarak temsil edilir.

Normalleştirme sonrasında üs izin verilen +3 sınırını aşarsa simülatör `FLOAT OVERFLOW` hatası üretir. Bu gösterimde 7,5 en büyük pozitif değerdir; ancak toplama sonunda kesme yapılabildiği için, 7,5'in biraz üzerindeki bir ara sonuç doğrudan taşma hatası oluşturmayabilir. Sonuç sıfıra çok yakın olduğu için gerçek üs −4'ün altına düşerse sayı sıfır kabul edilir; bu durum alt taşmadır. Sıfır özel olarak `00000000` biçiminde gösterilir.

## 3. Tasarım kararları
(her üye en az bir karar; belirsiz durumlarda ne seçtiniz ve neden)

**Kendi hex kontrolümüz (Rol A):** Hex değerleri doğrulamak için Python'un `int(x, 16)` fonksiyonu yerine kendi `is_hex` fonksiyonumuzu yazdık. `int("0x1A", 16)` ve `int("1_A", 16)` hata vermeden kabul ediliyor, oysa bunlar geçerli Vole satırları değil. `is_hex` yalnızca 0–9 ve A–F karakterlerine izin verdiği için bu tür satırlar yükleme hatası olarak yakalanıyor.
Rol C: Test çalıştırıcısı `tests/` dizinindeki `.txt` dosyalarını otomatik bulur ve her biri için aynı ada sahip `.expected` dosyasını arar. Beklenen çıktılar simülatörün çıktısından kopyalanmamış, test programının işlemleri elle izlenerek hazırlanmıştır; bu sayede test, simülatörün kendi hatalı sonucunu doğru kabul etmez.

## 4. Çözdüğümüz sorunlar
| Sorun | Kim buldu | Nasıl çözüldü |
|---|---|---|
| UTF-8 olmayan bir dosya açılınca program `UnicodeDecodeError` ile çöküyordu | Baran | `load_program` içindeki `except` satırına `UnicodeDecodeError` eklendi; artık "cannot open file" hatası yazılıyor |
| `parse_line` yanlışlıkla `Memory` sınıfının içine girintilenmişti, çağrılınca `AttributeError` alınıyordu | Baran | Girinti düzeltildi, fonksiyon modül düzeyine taşındı |
| | | |
| Beklenen ve gerçek çıktılar farklı satır sonu biçimleriyle (CRLF/LF) kaydedildiğinde karşılaştırma başarısız olabiliyordu. | Şükran Sueda Öztop | `.gitattributes`, test dosyalarının satır sonlarını LF olarak sabitler. Çalıştırıcı, karşılaştırmadan önce metni `splitlines()` ile satırlara ayırır; ardından satır sonlarındaki boşlukları ve fazladan sondaki boş satırları temizler. Böylece CRLF/LF farkı karşılaştırmayı bozmaz. |

## 5. Testler
- Test listesi ve neyi denediği
- **`loader_errors` (Baran):** Yorum ve boş satırların atlandığını, doğru satırların kabul edildiğini ve 5 farklı hatalı satırın (eksik `:`, hex olmayan karakter, yanlış uzunlukta değer, yanlış uzunlukta adres, belleğe sığmayan değer) doğru satır numarası ve mesajla raporlandığını dener.
- **`memory_output` (Baran):** 1, 2, 3, D ve E komutlarını (doğrudan ve dolaylı okuma/yazma) ve F komutunun 4 modunu (hex, işaretli, karakter, float) dener. İşaretli modda 128 ve üstü değerler (80, FF) özellikle seçildi.
- Sonuç: X/Y geçti

## 6. YZ kullanımı (özet)
(ayrıntı her üyenin DIR formunda)
