"""
float8.py — 8 bitlik kayan nokta
Sorumlu: Rol C — Şükran Sueda Öztop

Biçim (Brookshear, Bölüm 1.7):   s eee mmmm
  s    : işaret biti
  eee  : üs, 4-fazlalık (excess-4) gösterim
  mmmm : mantis, taban noktası solunda (0.mmmm)

Bu modülün yapması gerekenler (proje dokümanından):
  [x] Baytı alanlara ayır / alanlardan bayt oluştur
  [ ] 6 işlem kodu: hizala, topla, normalleştir, KES (asla yuvarlama)  — ör. 2½ + ⅛ = 2½
  [x] Sıfır = 00000000
  [ ] Üs > 3  -> FLOAT OVERFLOW ile dur ;  üs < -4 -> 0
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
    raise NotImplementedError("6 işlem kodu toplama algoritması eklenecek")
