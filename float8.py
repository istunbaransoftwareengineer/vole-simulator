"""
float8.py — 8 bitlik kayan nokta
Sorumlu: Rol C — Şükran Sueda Öztop

Biçim (Brookshear, Bölüm 1.7):   s eee mmmm
  s    : işaret biti
  eee  : üs, 4-fazlalık (excess-4) gösterim
  mmmm : mantis, taban noktası solunda (0.mmmm)

Bu modülün yapması gerekenler (proje dokümanından):
  [ ] Baytı alanlara ayır / alanlardan bayt oluştur
  [ ] 6 işlem kodu: hizala, topla, normalleştir, KES (asla yuvarlama)  — ör. 2½ + ⅛ = 2½
  [ ] Sıfır = 00000000
  [ ] Üs > 3  -> FLOAT OVERFLOW ile dur ;  üs < -4 -> 0
  [ ] Yalnızca tam sayı ve bit işlemleri — Python float YALNIZCA F komutu X=3 yazdırmada
"""
