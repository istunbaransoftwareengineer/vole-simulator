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
from float8 import float8_to_float

class Memory:
    def __init__(self):
        self.cells = [0] * 256
        self.snapshot = list(self.cells)

    def read(self, address):
        return self.cells[address & 0xFF]

    def write(self, address, value):
        self.cells[address & 0xFF] = value & 0xFF

    def take_snapshot(self):
        self.snapshot = list(self.cells)

    def changed_cells(self):
        changed = []
        for address in range(256):
            if self.cells[address] != self.snapshot[address]:
                changed.append(address)
        return changed

HEX_DIGITS = "0123456789ABCDEFabcdef"

def is_hex(text):
    for ch in text:
        if ch not in HEX_DIGITS:
            return False
    return text != ""

def parse_line(line):
    line = line.split(";")[0]
    line = line.strip()
    if line == "":
        return None
    parts = line.split(":")
    if len(parts) != 2:
        raise ValueError(f"missing ':' in '{line}'")
    address_text = parts[0].strip()
    value_text = parts[1].strip()
    if not is_hex(address_text) or not is_hex(value_text):
        raise ValueError(f"invalid hex value '{line}'")
    if len(address_text) != 2:
        raise ValueError(f"address must be 2 hex digits in '{line}'")
    if len(value_text) not in (2, 4):
        raise ValueError(f"value must be 2 or 4 hex digits in '{line}'")
    address = int(address_text, 16)
    values = []
    for i in range(0, len(value_text), 2):
        values.append(int(value_text[i:i+2], 16))
    if address + len(values) > 256:
        raise ValueError(f"value does not fit in memory in '{line}'")
    return address, values

def load_program(path):
    memory = Memory()
    errors = []
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
    except (OSError, UnicodeDecodeError):
        errors.append(f"cannot open file '{path}'")
        return memory, errors

    for number, line in enumerate(lines, start=1):
        try:
            result = parse_line(line)
        except ValueError as e:
            errors.append(f"Line {number}: {e}")
            continue
        if result is None:
            continue
        address, values = result
        for i in range(len(values)):
            memory.write(address + i, values[i])

    memory.take_snapshot()
    return memory, errors

def execute_memory_op(cpu, opcode, r, s, t):
    xy = (s << 4) | t
    if opcode == 1:
        cpu.registers[r] = cpu.memory.read(xy)
    elif opcode == 2:
        cpu.registers[r] = xy
    elif opcode == 3:
        cpu.memory.write(xy, cpu.registers[r])
    elif opcode == 0xD:
        address = cpu.registers[t]
        cpu.registers[r] = cpu.memory.read(address)
    elif opcode == 0xE:
        address = cpu.registers[t]
        cpu.memory.write(address, cpu.registers[r])
    elif opcode == 0xF:
        value = cpu.registers[r]
        if t == 0:
            text = f"{value:02X}"
        elif t == 1:
            if value >= 128:
                text = str(value - 256)
            else:
                text = str(value)
        elif t == 2:
            text = chr(value)
        elif t == 3:
            text = str(float8_to_float(value))
        else:
            return
        cpu.output.append(text)
