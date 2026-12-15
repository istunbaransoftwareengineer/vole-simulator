from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")


def temizle(metin):
    satirlar = [satir.rstrip() for satir in metin.splitlines()]
    while satirlar and satirlar[-1] == "":
        satirlar.pop()
    return satirlar


tests_dir = Path(__file__).resolve().parent / "tests"
project_root = tests_dir.parent
vole_script = project_root / "vole.py"
txt_files = sorted(tests_dir.glob("*.txt"))

gecen = 0
kalan = 0
eksik = 0

for txt_file in txt_files:
    result = subprocess.run(
        [sys.executable, str(vole_script), str(txt_file)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    expected_file = txt_file.with_suffix(".expected")
    if not expected_file.exists():
        print(f"EKSİK  {txt_file.name}")
        eksik += 1
        continue

    gelen = temizle(result.stdout)
    beklenen_metin = expected_file.read_text(encoding="utf-8")
    beklenen = temizle(beklenen_metin)

    if gelen == beklenen:
        print(f"GEÇTİ  {txt_file.name}")
        gecen += 1
    else:
        print(f"KALDI  {txt_file.name}")
        kalan += 1

        for i in range(max(len(gelen), len(beklenen))):
            gelen_satir = gelen[i] if i < len(gelen) else "<satır yok>"
            beklenen_satir = beklenen[i] if i < len(beklenen) else "<satır yok>"
            if gelen_satir != beklenen_satir:
                print(f"  satır {i + 1}: beklenen {beklenen_satir}")
                print(f"  satır {i + 1}: gelen    {gelen_satir}")
                break

print(f"\nÖzet: {gecen} GEÇTİ, {kalan} KALDI, {eksik} EKSİK")
