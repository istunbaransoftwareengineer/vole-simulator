# Vole Makinesi Simülatörü — Proje Raporu

BIL101 · 2026-2027 Güz · Ekip: Baran Kemal Kılıç, Oğuz Andıç, Şükran Sueda Öztop

## 1. Ekip ve roller
| Rol | Üye | Dosyalar |
|---|---|---|
| A · Bellek ve yükleyici | Baran Kemal Kılıç | memory.py, vole.py |
| B · CPU çekirdeği | Oğuz Andıç | cpu.py |
| C · Kayan nokta ve test | Şükran Sueda Öztop | float8.py, tests/, run_tests.py |

## 2. Simülatör nasıl çalışır
### 2.1 Genel akış
Simülatör `vole.py` dosyasındaki `main()` fonksiyonuyla başlar:

1. `parse_args` komut satırını okur: program dosyası, isteğe bağlı `--trace` ve `--start XY`. Argümanlar hatalıysa bir mesaj yazılır ve program çökmeden durur.
2. `load_program` dosyayı satır satır okuyup belleğe yükler. Hatalı satır varsa bütün hatalar `LOAD ERRORS:` başlığı altında yazılır ve program çalıştırılmaz.
3. Hata yoksa CPU oluşturulur ve PC, `--start` verildiyse o adrese, verilmediyse `00` adresine ayarlanır. `cpu.run()` getir–çöz–yürüt döngüsünü HALT komutuna, bir hataya (INVALID INSTRUCTION, FLOAT OVERFLOW) ya da 1000 adım sınırına kadar sürdürür.
4. Son olarak `OUTPUT`, yalnızca `--trace` verildiyse `TRACE` ve ardından `FINAL STATE` bölümleri yazdırılır.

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

CPU çekirdeği, 16 adet genel amaçlı yazmaç (R0–RF), 8 bitlik Program Counter (PC) ve 16 bitlik Instruction Register (IR) kullanılarak gerçekleştirilmiştir.

Komutların çalıştırılması üç temel aşamadan oluşur:

- **Fetch:** PC'nin gösterdiği bellek adresinden iki bayt okunarak 16 bitlik komut oluşturulur. Ardından PC iki artırılır. PC, 8 bitlik olduğu için adres hesaplamalarında 256 moduna göre döner.
- **Decode:** IR içerisindeki komut; opcode, r, s ve t olmak üzere dört adet 4 bitlik alana ayrılır. Opcode, hangi işlemin gerçekleştirileceğini belirler.
- **Execute:** Çözümlenen komut ilgili işlem fonksiyonunda yürütülür. İşlem sonucunda yazmaçlar, bellek veya PC güncellenebilir.

CPU çekirdeğinde MOVE, ADD, OR, AND, XOR, ROTATE, JUMP ve HALT komutları uygulanmıştır. ADD işleminde sonuç 8 bit olarak saklanır. Ayrıca işaretli sayı aralığı (-128 ile +127) kontrol edilerek taşma durumu belirlenir. Taşma gerçekleştiğinde sonuç yine düşük 8 bit üzerinden yazmaca kaydedilir ve TRACE çıktısında `(overflow)` bilgisi gösterilir.

JUMP komutu koşullu çalışır. İlgili yazmaç ile R0 değerleri eşitse PC, komutun belirttiği adrese yönlendirilir. HALT komutu ise programın çalışmasını sonlandırır. CPU ayrıca 1000 komutluk adım sınırı uygulayarak sonsuz döngülerin kontrolsüz çalışmasını engeller.

Bellek üzerinden gerçekleştirilen yazma ve yükleme işlemleri, komutların bulunduğu bellek alanını da değiştirebilir. Fetch aşaması her seferinde güncel bellek içeriğini okuduğundan, değiştirilmiş bir komut daha sonra yeniden çalıştırılabilir. Bu yapı kendini değiştiren kodun çalıştırılmasını mümkün kılar.

Komutların okunabilir biçimde gösterilmesi için disassembler kullanılmıştır. Bu yapı opcode ve diğer komut alanlarını MOVE, ADD, JUMP gibi açıklayıcı metinlere dönüştürür.

TRACE mekanizması her komutun adım numarasını, başlangıç PC adresini, IR değerini, komut açıklamasını ve işlem sonucunda oluşan değişiklikleri kaydeder. Yazmaç değişiklikleri, bellek değişiklikleri, çıktı işlemleri ve taşma bilgisi bu kayıtlarda gösterilir.

### 2.4 Kayan nokta (Rol C)
Simülatörde kayan nokta sayıları 8 bit ile gösterilir: 1 işaret biti, 3 üs biti ve 4 kesir biti. İşaret biti 0 olduğunda sayı pozitif, 1 olduğunda negatiftir. Üs alanı 4 fazlalık (excess-4) gösterimindedir; saklanan üs değerinden 4 çıkarılarak gerçek üs bulunur. Böylece gerçek üs −4 ile +3 arasında olabilir. Kesir alanı ikilik tabanda `0.mmmm` olarak yorumlanır. En büyük pozitif temsil edilebilir sayı `0.1111₂ × 2³ = 7,5` değeridir.

Toplama sırasında önce üsleri eşitlemek için küçük üslü sayının kesri sağa kaydırılır. Ardından işaretlere göre kesirler toplanır veya çıkarılır. Sonuç temsil biçimine uyacak şekilde normalleştirilir ve 4 bitlik kesir alanına sığmayan düşük anlamlı bitler yuvarlanmadan kesilir. Örneğin `2,5 + 0,125` işleminin tam sonucu `2,625` olsa da kesme nedeniyle sonuç `2,5` olarak temsil edilir.

Normalleştirme sonrasında üs izin verilen +3 sınırını aşarsa simülatör `FLOAT OVERFLOW` hatası üretir. Bu gösterimde 7,5 en büyük pozitif değerdir; ancak toplama sonunda kesme yapılabildiği için, 7,5'in biraz üzerindeki bir ara sonuç doğrudan taşma hatası oluşturmayabilir. Sonuç sıfıra çok yakın olduğu için gerçek üs −4'ün altına düşerse sayı sıfır kabul edilir; bu durum alt taşmadır. Sıfır özel olarak `00000000` biçiminde gösterilir.

## 3. Tasarım kararları
**Kendi hex kontrolümüz (Rol A):** Hex değerleri doğrulamak için Python'un `int(x, 16)` fonksiyonu yerine kendi `is_hex` fonksiyonumuzu yazdık. `int("0x1A", 16)` ve `int("1_A", 16)` hata vermeden kabul ediliyor, oysa bunlar geçerli Vole satırları değil. `is_hex` yalnızca 0–9 ve A–F karakterlerine izin verdiği için bu tür satırlar yükleme hatası olarak yakalanıyor.

**Test çalıştırıcı (Rol C):** Test çalıştırıcısı `tests/` dizinindeki `.txt` dosyalarını otomatik bulur ve her biri için aynı ada sahip `.expected` dosyasını arar. Beklenen çıktılar simülatörün çıktısından kopyalanmamış, test programının işlemleri elle izlenerek hazırlanmıştır; bu sayede test, simülatörün kendi hatalı sonucunu doğru kabul etmez.

**ADD işleminde taşma kontrolü (Rol B):** ADD komutunda toplama sonucu 8 bit olarak saklanır. Ancak işaretli sayılarda taşma olup olmadığını belirlemek için operandlar önce işaretli sayı olarak değerlendirilir. Toplamın -128 ile +127 aralığının dışında kalması durumunda taşma bayrağı etkinleştirilir. Sonuç yine de düşük 8 bit üzerinden yazmaca kaydedilir. Bu yaklaşım sayesinde Vole işlemcisinin 8 bitlik sonuç yapısı korunurken işaretli sayı taşmaları da ayrıca tespit edilebilir. Taşma bilgisi TRACE çıktısında gösterilir.

## 4. Çözdüğümüz sorunlar
| Sorun | Kim buldu | Nasıl çözüldü |
|---|---|---|
| UTF-8 olmayan bir dosya açılınca program `UnicodeDecodeError` ile çöküyordu | YZ'nin kod incelemesiyle ortaya çıktı; Baran Kemal Kılıç düzeltti | `load_program` içindeki `except` satırına `UnicodeDecodeError` eklendi; artık "cannot open file" hatası yazılıyor |
| `parse_line` yanlışlıkla `Memory` sınıfının içine girintilenmişti, çağrılınca `AttributeError` alınıyordu | Baran Kemal Kılıç | Girinti düzeltildi, fonksiyon modül düzeyine taşındı |
| Beklenen ve gerçek çıktılar farklı satır sonu biçimleriyle (CRLF/LF) kaydedildiğinde karşılaştırma başarısız olabiliyordu. | Şükran Sueda Öztop | `.gitattributes`, test dosyalarının satır sonlarını LF olarak sabitler. Çalıştırıcı, karşılaştırmadan önce metni `splitlines()` ile satırlara ayırır; ardından satır sonlarındaki boşlukları ve fazladan sondaki boş satırları temizler. Böylece CRLF/LF farkı karşılaştırmayı bozmaz. |
| ADD komutunda işaretli sayı taşması oluştuğunda bu durumun TRACE çıktısında gösterilmemesi | Oğuz Andıç | ADD işleminde operandlar işaretli sayıya dönüştürülerek toplamın -128 ile +127 aralığında olup olmadığı kontrol edildi. Taşma oluştuğunda TRACE çıktısına `(overflow)` bilgisi eklendi. |
| F komutunda geçersiz çıktı modu değerlerinin kabul edilmesi | Oğuz Andıç | Çıktı modu değeri 3'ten büyük olduğunda `ValueError` oluşturularak komutun `INVALID INSTRUCTION` olarak değerlendirilmesi sağlandı. |

## 5. Testler
Test çalıştırıcı (`run_tests.py`) `tests/` içindeki her `.txt` dosyasını simülatörle çalıştırır ve çıktıyı aynı adlı `.expected` dosyasıyla karşılaştırır. Beklenen çıktıların hepsi elle hesaplanmıştır.

- **`loader_errors` (Baran):** Yorum ve boş satırların atlandığını, doğru satırların kabul edildiğini ve 5 farklı hatalı satırın (eksik `:`, hex olmayan karakter, yanlış uzunlukta değer, yanlış uzunlukta adres, belleğe sığmayan değer) doğru satır numarası ve mesajla raporlandığını dener.
- **`memory_output` (Baran):** 1, 2, 3, D ve E komutlarını (doğrudan ve dolaylı okuma/yazma) ve F komutunun 4 modunu (hex, işaretli, karakter, float) dener. İşaretli modda 128 ve üstü değerler (80, FF) özellikle seçildi.
- **`rolb_1` (Oğuz Andıç):** ADD ve koşullu JUMP komutlarıyla oluşturulan döngünün doğru çalışmasını ve programın beklenen adım sayısında HALT komutuna ulaşmasını dener.
- **`rolb_2` (Oğuz Andıç):** ADD komutunda 7F ve 01 değerlerinin toplanmasını ve sonucun 8 bitlik biçimde 80 olarak saklanmasını dener.
- **`float_add_truncate` (Şükran Sueda Öztop):** Kayan nokta toplamasında sonucun yuvarlanmayıp kesildiğini dener; 2,5 + 0,125 işleminin sonucu 2,5 olarak kalır.
- **`float_overflow` (Şükran Sueda Öztop):** Toplama sonucunun üssü 3'ü aştığında simülatörün yanlış değer üretmek yerine FLOAT OVERFLOW mesajıyla durduğunu dener.

**Sonuç: 6/6 test geçti** (`python run_tests.py` → 6 GEÇTİ, 0 KALDI, 0 EKSİK).

## 6. YZ kullanımı (özet)
**Oğuz Andıç – Rol B (CPU Çekirdeği / İP2):** CPU çekirdeğinin geliştirilmesi sırasında ChatGPT'den kod açıklama, hata ayıklama ve test sonuçlarını değerlendirme konularında turuncu (sınırlı) düzeyde destek alınmıştır.

**Oğuz Andıç – İP4 (Rapor ve Sunum):** Proje raporunun hazırlanması, teknik açıklamaların düzenlenmesi ve metinlerin dil bakımından iyileştirilmesi sırasında yeşil (serbest) düzeyde ChatGPT desteğinden yararlanılmıştır.

**Baran Kemal Kılıç – Rol A (Bellek, yükleyici, çıktı / İP1):** Claude Code (Anthropic, Claude Opus 5.5) ile turuncu (sınırlı) düzeyde çalışıldı. YZ, Python kavramlarını açıkladı, `memory.py` ve `vole.py` için boşluklu şablonlar verdi ve yazılan kodu inceledi; takılınan bazı boşluklarda birkaç satırlık cevap doğrudan alındı ve DIR formunda beyan edildi. Baran'ın commit'leri onayıyla YZ aracı tarafından atıldı (commit mesajlarında `Co-Authored-By` satırı bulunur).

**Baran Kemal Kılıç – İP3b (Testlerin beklenen sonuçları):** `loader_errors` ve `memory_output` testlerinin beklenen çıktıları elle hesaplandı; YZ sonuç vermedi, yalnızca yönlendirici sorular sordu ve gerekli kavramları açıkladı. Test girdi programlarını YZ önerdi.

**Baran Kemal Kılıç – İP4 (Rapor ve sunum):** Rol A bölümlerinin teknik içeriği Baran'ın cevaplarından geldi; YZ yeşil (serbest) düzeyde dil ve düzen desteği verdi (bölümlerin yazımı, ekip tablosu, test bölümünün düzeni, README).

**Şükran Sueda Öztop – İP3a (Kayan Nokta):** float8.py modülünü geliştirirken ChatGPT'den kavram açıklaması ve yazdığım kodun gözden geçirilmesi konularında turuncu (sınırlı) düzeyde destek almıştır.

**Şükran Sueda Öztop – İP4 (Rapor ve Sunum):** Rapor ve sunum metninin dilinin düzenlenmesi konusunda Meta AI'dan yeşil (serbest) düzeyde destek almıştır.

Ayrıntılı YZ kullanım süreçleri, her ekip üyesinin kendi İSTÜN YZ Kullanım Beyanı (DIR) formunda açıklanmıştır.
