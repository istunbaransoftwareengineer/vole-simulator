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

def print_load_errors(errors):
    print("LOAD ERRORS:")
    for error in errors:
        print("  " + error)
    print(f"{len(errors)} error(s) found. Program not run.")

def print_output(cpu):
    print("OUTPUT:")
    for line in cpu.output:
        print("  " + line)

def print_trace(cpu):
    print("TRACE:")
    print("  STEP PC IR    INSTRUCTION            EFFECT")
    for entry in cpu.trace:
        line = (f"  {entry['step']:4} {entry['pc']:02X} {entry['ir']:04X}  "
                f"{entry['instruction']:<23}{entry['effect']}")
        print(line.rstrip())

def register_line(cpu, first, last):
    parts = []
    for i in range(first, last):
        parts.append(f"R{i:X}={cpu.registers[i]:02X}")
    return " ".join(parts)


def print_final_state(cpu, memory):
    print("FINAL STATE:")
    print(f"  {cpu.stop_reason} at PC={cpu.stop_pc:02X} after {cpu.step_count} steps")
    print("  " + register_line(cpu, 0, 8))
    print("  " + register_line(cpu, 8, 16))
    changed = memory.changed_cells()
    if changed:
        parts = []
        for address in changed:
            parts.append(f"[{address:02X}]={memory.read(address):02X}")
        text = " ".join(parts)
    else:
        text = "none"
    print("  Changed memory: " + text)

def main():
    try:
        path, trace, start = parse_args(sys.argv[1:])
    except ValueError as e:
        print(e)
        return
    memory, errors = load_program(path)
    if errors:
        print_load_errors(errors)
        return
    cpu = CPU(memory)
    cpu.pc = start
    cpu.run()
    print_output(cpu)
    if trace:
        print_trace(cpu)
    print_final_state(cpu, memory)


if __name__ == "__main__":
    main()
