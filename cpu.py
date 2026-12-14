
"""
cpu.py — Yazmaçlar, komut döngüsü ve komutlar
Sorumlu: Rol B

16 adet yazmaç: R0 - RF
PC: 1 byte
IR: 2 byte

Rol B komutları:
4: MOVE
5: ADD
7: OR
8: AND
9: XOR
A: ROTATE
B: JUMP
C: HALT
"""
from memory import execute_memory_op
from float8 import add_float8, FloatOverflowError

class CPU:

    def __init__(self, memory):

        self.memory = memory

        # 16 adet genel amaçlı yazmaç
        self.registers = [0] * 16

        # Program sayacı (1 byte)
        self.pc = 0

        # Komut yazmacı (2 byte)
        self.ir = 0

        # Program durumu
        self.halted = False

        # Çıktılar
        self.output = []
        self.trace = []

        # Taşma bilgisi
        self.overflow = False

        # Adım sayısı
        self.step_count = 0
        # Programın durma bilgileri
        self.stop_reason = None
        self.stop_pc = None

    # --------------------------------
    # FETCH: Komutu bellekten okuma
    # --------------------------------

    def fetch_instruction(self):

        high_byte = self.memory.read(self.pc)

        low_byte = self.memory.read((self.pc + 1) & 0xFF)

        self.ir = (high_byte << 8) | low_byte

        # PC iki artırılır
        self.pc = (self.pc + 2) & 0xFF

        return self.ir

    # --------------------------------
    # DECODE: Komutu çözme
    # --------------------------------

    def decode_instruction(self):

        opcode = (self.ir >> 12) & 0xF

        r = (self.ir >> 8) & 0xF

        s = (self.ir >> 4) & 0xF

        t = self.ir & 0xF

        return opcode, r, s, t

    # --------------------------------
    # DISASSEMBLER
    # --------------------------------

    def disassemble(self, opcode, r, s, t):

     commands = {

        # Rol B komutları
        4: f"MOVE R{t:X} <- R{s:X}",
        5: f"ADD R{r:X} <- R{s:X} + R{t:X}",
        7: f"OR R{r:X} <- R{s:X} | R{t:X}",
        8: f"AND R{r:X} <- R{s:X} & R{t:X}",
        9: f"XOR R{r:X} <- R{s:X} ^ R{t:X}",
        10: f"ROTATE R{r:X} RIGHT {t}",
        11: f"JUMP R{r:X} -> {s:X}{t:X}",
        12: "HALT",

        # Rol A komutları
        1: f"LOAD R{r:X} <- [{s:X}{t:X}]",
        2: f"LOAD R{r:X} <- {s:X}{t:X}",
        3: f"STORE [{s:X}{t:X}] <- R{r:X}",
        13:f"LOAD R{r:X} <- [R{t:X}]",
        14:f"STORE [R{t:X}] <- R{r:X}",
        15: f"OUT R{r:X} as {['hex', 'signed', 'char', 'float'][t] if t < 4 else 'INVALID'}",

        # Rol C komutu
        6: f"FADD R{r:X} <- R{s:X} + R{t:X}"
    }

     return commands.get(opcode, "INVALID INSTRUCTION")
    # --------------------------------
    # EXECUTE: Komutu çalıştırma
    # --------------------------------

    
    def execute_instruction(self, opcode, r, s, t):

        self.overflow = False
       
        if opcode == 4:

         # MOVE: S register'indeki değeri T register'ine kopyala
           self.registers[t] = self.registers[s]
            
        elif opcode == 5:

            # ADD - 8 bitlik toplama

            a = self.registers[s]
            b = self.registers[t]

            result = a + b

            # İşaretli sayı dönüşümü
            signed_a = a if a < 128 else a - 256
            signed_b = b if b < 128 else b - 256

            signed_result = signed_a + signed_b

            # Taşma kontrolü
            self.overflow = (
                signed_result < -128 or signed_result > 127
            )

            # Sonuç düşük 8 bit olarak saklanır
            self.registers[r] = result & 0xFF

        elif opcode == 7:

            # OR
            self.registers[r] = (
                self.registers[s] | self.registers[t]
            ) & 0xFF

        elif opcode == 8:

            # AND
            self.registers[r] = (
                self.registers[s] & self.registers[t]
            ) & 0xFF

        elif opcode == 9:

            # XOR
            self.registers[r] = (
                self.registers[s] ^ self.registers[t]
            ) & 0xFF

        elif opcode == 10:

            # ROTATE RIGHT
            value = self.registers[r]
            count = t % 8

            if count != 0:

                self.registers[r] = (
                    (value >> count) |
                    (value << (8 - count))
                ) & 0xFF

        elif opcode == 11:

            # Koşullu JUMP
            if self.registers[r] == self.registers[0]:

                self.pc = (s << 4) | t

        elif opcode == 6:

            try:
                self.registers[r] = add_float8(
                    self.registers[s],
                    self.registers[t]
                )

            except FloatOverflowError:
                self.halted = True
                self.stop_reason = "FLOAT OVERFLOW"
                self.stop_pc = self.current_pc
        
        elif opcode == 12:

            # HALT
            self.halted = True
            self.stop_reason = "HALT"
            self.stop_pc = self.current_pc

        elif opcode in (1, 2, 3, 13, 14, 15):

            if opcode == 15 and t > 3:
                raise ValueError("INVALID INSTRUCTION")

            execute_memory_op(self, opcode, r, s, t)
        
        elif opcode == 0:

            # Geçersiz komut
            raise ValueError(
                f"INVALID INSTRUCTION at PC={self.current_pc:02X}"
            )

        else:

            # Diğer rollerin sorumlu olduğu komutlar
            raise NotImplementedError(
                f"Opcode {opcode:X} is handled by another module"
            )

    # --------------------------------
    # STEP: Bir komut çalıştırma
    # --------------------------------

    def step(self):
        if self.halted:
            return

        if self.step_count >= 1000:
            self.halted = True
            self.stop_reason = "STEP LIMIT REACHED"
            self.stop_pc = self.pc
            return
     

       # Mevcut PC değerini sakla
        self.current_pc = self.pc

        # Eski yazmaçları sakla
        old_registers = self.registers.copy()
        old_memory = self.memory.cells.copy()
        old_output = self.output.copy()

        old_pc = self.pc

        # FETCH
        self.fetch_instruction()

        # DECODE
        opcode, r, s, t = self.decode_instruction()

        # Komutun metinsel karşılığı
        instruction = self.disassemble(
            opcode, r, s, t
        )

       # EXECUTE
        try:
            self.execute_instruction(opcode, r, s, t)

        except ValueError:
            if opcode != 0 and not (opcode == 15 and t > 3):
                raise

            self.halted = True
            self.stop_reason = "INVALID INSTRUCTION"
            self.stop_pc = self.current_pc

        # Değişen bellek hücrelerini bul
        changed_memory = {}

        for address in range(256):
            if old_memory[address] != self.memory.cells[address]:
                changed_memory[f"[{address:02X}]"] = self.memory.cells[address]

        # Yeni output değerlerini bul
        changed_output = self.output[len(old_output):]

        # Adım sayısını artır
        self.step_count += 1

        # Değişen yazmaçları bul
        changed_registers = {}

        for i in range(16):
            if old_registers[i] != self.registers[i]:
                changed_registers[f"R{i:X}"] = self.registers[i]

        # EFFECT bilgisini oluştur
        effect_parts = []

        for register, value in changed_registers.items():
            effect_parts.append(f"{register}={value:02X}")

        if self.overflow:
            effect_parts.append("(overflow)")
        
        for address, value in changed_memory.items():
            effect_parts.append(f"{address}={value:02X}")

        for value in changed_output:
            effect_parts.append(f"output: {value}")

        effect = " ".join(effect_parts)

        # TRACE kaydı
        self.trace.append({
            "step": self.step_count,
            "pc": self.current_pc,
            "ir": self.ir,
            "instruction": instruction,
            "changed_registers": changed_registers,
            "changed_memory": changed_memory,
            "changed_output": changed_output,
            "effect": effect,
            "overflow": self.overflow,
            "old_pc": old_pc,
            "next_pc": self.pc
        })
    # --------------------------------
    # RUN: Programı çalıştırma
    # --------------------------------

    def run(self):

        while not self.halted:

            self.step()

        return self.output
