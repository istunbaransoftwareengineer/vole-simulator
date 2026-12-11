"""
float8.py — 8 bitlik kayan nokta
Sorumlu: Rol C — Şükran Sueda Öztop

Biçim (Brookshear, Bölüm 1.7):   s eee mmmm
  s    : işaret biti
  eee  : üs, 4-fazlalık (excess-4) gösterim
  mmmm : mantis, taban noktası solunda (0.mmmm)

Bu modülün yapması gerekenler (proje dokümanından):
  [x] Baytı alanlara ayır / alanlardan bayt oluştur
  [x] 6 işlem kodu: hizala, topla, normalleştir, KES (asla yuvarlama)  — ör. 2½ + ⅛ = 2½
  [x] Sıfır = 00000000
  [x] Üs > 3  -> FLOAT OVERFLOW ile dur ;  üs < -4 -> 0
  [x] Yalnızca tam sayı ve bit işlemleri — Python float YALNIZCA F komutu X=3 yazdırmada
"""


class FloatOverflowError(OverflowError):
    """Üs +3 sınırını aştığında (FLOAT OVERFLOW) fırlatılır."""


def decode_float8(byte):
    """8 bitlik tam sayıyı (sign, exp_bits, mantissa) alanlarına ayırır."""
    byte = byte & 0xFF
    sign = (byte >> 7) & 1
    exp_bits = (byte >> 4) & 0b111
    mantissa = byte & 0b1111
    return sign, exp_bits, mantissa


def encode_float8(sign, exp_bits, mantissa):
    """(sign, exp_bits, mantissa) alanlarını 8 bitlik bir baytta birleştirir."""
    return ((sign & 1) << 7) | ((exp_bits & 0b111) << 4) | (mantissa & 0b1111)


def float8_to_float(byte):
    """F komutu X=3 çıktısı için 8 bit kayan noktalı sayıyı Python float değerine çevirir."""
    sign, exp_bits, mantissa = decode_float8(byte)
    if (byte & 0xFF) == 0 or mantissa == 0:
        return 0.0
    exp = exp_bits - 4
    value = (mantissa / 16.0) * (2 ** exp)
    return -value if sign else value


def add_float8(byte_a, byte_b):
    """6 işlem kodu: İki 8 bitlik kayan noktalı sayıyı bit işlemleriyle toplar."""
    sign_a, exp_a, mant_a = decode_float8(byte_a)
    sign_b, exp_b, mant_b = decode_float8(byte_b)

    if mant_a == 0 and mant_b == 0:
        return 0
    if mant_a == 0:
        return byte_b & 0xFF
    if mant_b == 0:
        return byte_a & 0xFF

    # Hizalama sırasında sağdan bit kaybetmemek için mantisleri 8 bit sola genişletiyoruz
    m_a = mant_a << 8
    m_b = mant_b << 8

    if exp_a >= exp_b:
        m_b >>= (exp_a - exp_b)
        exp_bits = exp_a
    else:
        m_a >>= (exp_b - exp_a)
        exp_bits = exp_b

    val_a = -m_a if sign_a else m_a
    val_b = -m_b if sign_b else m_b
    total = val_a + val_b

    if total == 0:
        return 0

    result_sign = 1 if total < 0 else 0
    if total < 0:
        total = -total

    # Normalleştirme: 4 bitlik mantis (11..8. bitler) [2048, 4096) aralığında olmalı
    while total >= (1 << 12):
        total >>= 1
        exp_bits += 1

    while total < (1 << 11):
        total <<= 1
        exp_bits -= 1

    if exp_bits > 7:
        raise FloatOverflowError("FLOAT OVERFLOW")
    if exp_bits < 0:
        return 0

    # Fazla bitleri kes (asla yuvarlama)
    mantissa = (total >> 8) & 0b1111
    return encode_float8(result_sign, exp_bits, mantissa)
