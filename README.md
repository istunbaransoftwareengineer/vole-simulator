# Vole Makinesi Simülatörü

BIL101 Bilgisayar Mühendisliğine Giriş — Dönem Projesi (2026-2027 Güz)
Teslim: **16 Aralık 2026, 23:59**

## Ekip

| Rol | Üye | Dosyalar |
|---|---|---|
| A · Bellek ve yükleyici | Baran Kemal Kılıç | `memory.py`, `vole.py` |
| B · CPU çekirdeği | Oğuz Andıç | `cpu.py` |
| C · Kayan nokta ve test | Şükran Sueda Öztop | `float8.py`, `tests/` |

> Roller proje başında seçilir ve sonradan değiştirilemez.

## Kullanım

```
python vole.py program.txt [--trace] [--start XY]
```

Çıktı sırası: `OUTPUT` → `TRACE` (yalnızca `--trace` ile) → `FINAL STATE`

## Testleri çalıştırma

```
python run_tests.py
```

## Klasör yapısı

```
vole.py        komut satırı ve çıktı            (Rol A)
memory.py      bellek, yükleyici, dosya okuma   (Rol A)
cpu.py         yazmaçlar, komut döngüsü          (Rol B)
float8.py      8 bitlik kayan nokta              (Rol C)
run_tests.py   test çalıştırıcı                 (Rol C)
tests/         test programları + .expected     (herkes 2 test)
examples/      hocanın verdiği 3 örnek program
docs/          katkı günlüğü, rapor, çıktı biçimi
```

## Ekip kuralları

- Herkes **yalnızca kendi adıyla** commit atar (`git config user.name` / `user.email` kendi bilgileriniz).
- Her gün küçük commit'ler — sonda tek büyük yükleme bireysel puanı düşürür.
- Her çalışma oturumundan sonra `docs/KATKI_GUNLUGU.md` güncellenir.
- Testlerin beklenen çıktıları **elle** hesaplanır (YZ ve simülatör kullanmak yasak).
- YZ kullanımı her üyenin DIR formuna yazılır.
