"""
vole.py — Komut satırı ve çıktı
Sorumlu: Rol A — Baran Kemal Kılıç

Kullanım:  python vole.py program.txt [--trace] [--start XY]

Bu modülün yapması gerekenler (proje dokümanından):
  [ ] Argümanları oku; --start yoksa 00'dan başla
  [ ] Yükleyici hata verirse hatalı satırları yazdır, çalıştırma
  [ ] Çıktı sırası:
        1. OUTPUT       — F komutunun ürettiği satırlar
        2. TRACE        — yalnızca --trace ile, adım başına bir satır
        3. FINAL STATE  — durma nedeni + PC, 16 yazmaç (hex), değişen bellek hücreleri
  [ ] Biçim videodakiyle BİREBİR aynı olmalı (bkz. docs/CIKTI_BICIMI.md)
"""

import sys
from memory import load_program, is_hex
from cpu import CPU

USAGE = "usage: python vole.py program.txt [--trace] [--start XY]"


def parse_args(args):
    path = None
    trace = False
    start = 0
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--trace":
            trace = True
        elif arg == "--start":
            i += 1
            if i >= len(args) or len(args[i]) != 2 or not is_hex(args[i]):
                raise ValueError("--start needs a 2-digit hex address, e.g. --start 0A")
            start = int(args[i], 16)
        elif path is None:
            path = arg
        else:
            raise ValueError(f"unexpected argument '{arg}'")
        i += 1
    if path is None:
        raise ValueError(USAGE)
    return path, trace, start
