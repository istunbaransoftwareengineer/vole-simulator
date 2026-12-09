"""
cpu.py — Yazmaçlar, komut döngüsü, komutlar
Sorumlu: Rol B — (ad soyad)

Bu modülün yapması gerekenler (proje dokümanından):
  [ ] 16 yazmaç R0–RF (1 bayt), PC (1 bayt), IR (2 bayt)
  [ ] Her adım: (a) PC ve PC+1'deki baytları IR'ye al  (b) PC += 2 (FE+2 = 00)  (c) çalıştır
  [ ] İşlem kodları: 4, 5, 7, 8, 9, A, B, C
        (1, 2, 3, D, E, F -> Rol A ;  6 -> Rol C'nin float8 modülü)
  [ ] 5: ikiye tümleyen toplama, düşük 8 bit; taşmayı trace'te bildir, durma
  [ ] C: işlenenlerden bağımsız HALT ;  0: INVALID INSTRUCTION at PC=XY
  [ ] 1000 adımdan sonra STEP LIMIT REACHED
  [ ] Ters çevirici (disassembler), ör. "ADD R2 <- R0 + R1"
  [ ] Trace satırı: adım no, PC, onaltılık IR, ters çevrilmiş komut, ne değişti
  [ ] Durunca PC sıfırlanmaz (ör. HALT at PC=0A)
"""
