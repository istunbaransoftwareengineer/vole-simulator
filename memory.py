"""
memory.py — Bellek, yükleyici, dosya okuma
Sorumlu: Rol A — (ad soyad)

Bu modülün yapması gerekenler (proje dokümanından):
  [ ] 256 hücrelik bellek (adres 00–FF), her hücre 1 bayt
  [ ] Hangi hücrelerin değiştiğini takip et (FINAL STATE'te yazdırılacak)
  [ ] Program dosyasını oku: her satır "ADDRESS: VALUE ; açıklama"
        - 4 basamaklı değer -> iki hücre (komut)
        - 2 basamaklı değer -> bir hücre (veri)
        - boş satır ve yalnızca açıklama içeren satır geçerli
  [ ] Geçersiz satırların TÜMÜNÜ satır numarasıyla listele; hata varsa programı çalıştırma
  [ ] Hiçbir girdide çökme
  [ ] Komutları ayrı listede TUTMA — program ve veri aynı bellekte
"""

class Memory:
    def __init__(self):
        self.cells = [0] * 256

    def read(self, address):
        return self.cells[address & 0xFF]

    def write(self, address, value):
        self.cells[address & 0xFF] = value & 0xFF
