# Kompiler Mini Bahasa Sunda
### Dialek Wewengkon Kuningan – Cilimus

Kompiler pikeun basa pamrograman **murni Sunda** anu ngahasilkeun kode Python. Sadaya kecap konci nyokot kosakata Sunda — teu aya kecap basa global sapertos `print` atawa `bool`. Sababaraha kecap konci ogé nyadiakeun sinonim has dialek Wewengkon Kuningan-Cilimus (`salilana`, `caritakeun`, jsb).

---

## ⚠️ PENTING: Ulah jalankeun file di jero folder `sunda_compiler/` sacara langsung

Conto **SALAH** (moal jalan, bakal kaluar `ImportError`):
```
python sunda_compiler/compiler.py
```
File-file di jero folder `sunda_compiler/` ngagunakeun *relative import* anu ngan bisa jalan lamun diaksés salaku **package** (ngaliwatan `jalankeun.py` atawa sanggeus diinstal). Mangga tuturkeun cara di handap.

---

## 1. Sarat Sistem

- **Python 3.10 atawa nu leuwih anyar** kudu kainstal heula.
  - Cek instalasi: jalankeun `python --version` di Command Prompt.
  - Lamun teu acan aya, unduh ti: https://www.python.org/downloads/
  - **Windows**: waktu nginstal Python, pastikeun pilihan **"Add Python to PATH"** dipariksa.

---

## 2. Cara Ngajalankeun (CARA PALING GAMPANG — DIREKOMENDASIKEUN)

**Teu kudu nginstal nanaon.** Cukup jalankeun `jalankeun.py` ti folder ieu:

### Windows

**Pilihan A — Klik dua kali (paling gampang):**
1. Klik dua kali file **`JALANKEUN.bat`** pikeun mode interaktif.
2. Atawa, sered (drag) file `.sunda` kana ikon `JALANKEUN.bat` pikeun langsung ngajalankeunna.

**Pilihan B — Tina Command Prompt / PowerShell:**
```
cd "lokasi\folder\Kompiler_Sunda_Installer"
python jalankeun.py conto.sunda
```

### Linux / macOS

```bash
cd lokasi/folder/Kompiler_Sunda_Installer
python3 jalankeun.py conto.sunda
```

### Mode Interaktif (tanpa nyebutkeun file)

```
python jalankeun.py
```
Bakal némbongkeun menu pikeun milih demo bawaan atawa nulis kode sorangan.

### Bantuan jeung Vérsi

```
python jalankeun.py --bantuan
python jalankeun.py --versi
```

---

## 3. Cara Alternatif: Instalasi Permanén (OPSIONAL — bisa diliwatan)

⚠️ **Cara ieu sipatna ékspériméntal.** Konfigurasi pip/setuptools béda-béda pisan antar komputer Windows (gumantung kana vérsi Python, vérsi pip, jeung setélan sistem), sahingga installer ieu kadangkala gagal kusabab faktor di luar kontrol kode ieu. **Lamun gagal, ulah hariwang** — cukup balik deui ka Bagian 2 di luhur (`jalankeun.py`), nu geus diuji jeung dijamin jalan di sagala kaayaan.

Lamun hoyong maké command global `sunda` ti mana waé:

### Windows
```
install_windows.bat
```

### Linux / macOS
```bash
chmod +x install_unix.sh
./install_unix.sh
```

Sanggeus diinstal suksés, command `sunda` bisa dipaké ti mana waé:
```
sunda conto.sunda
```

Pikeun ngahapus deui instalasi ieu: jalankeun `uninstall_windows.bat` atawa `uninstall_unix.sh`.

---

## 4. Struktur Proyék

```
Kompiler_Sunda_Installer/
├── jalankeun.py                 ← JALANKEUN IEU (cara utama, teu kudu instal)
├── JALANKEUN.bat                ← Klik dua kali (Windows, ngabungkus jalankeun.py)
├── install_windows.bat          ← Installer pip (opsional)
├── install_unix.sh              ← Installer pip (opsional)
├── uninstall_windows.bat        ← Uninstaller (opsional)
├── uninstall_unix.sh            ← Uninstaller (opsional)
├── pyproject.toml               ← Konfigurasi package Python
├── setup.py                     ← Fallback konfigurasi (pip heubeul)
├── README.md                    ← Ieu dokumén
├── DOKUMENTASI.md               ← Dokumentasi grammar & arsitéktur lengkep
├── conto.sunda                  ← Conto program
├── conto_dialek_kuningan.sunda  ← Conto dialek Kuningan-Cilimus
├── tests/
│   └── test_compiler.py         ← 31 uji otomatis
└── sunda_compiler/               ← Kode sumber kompiler (PACKAGE, ulah jalankeun langsung)
    ├── __init__.py
    ├── __main__.py
    ├── lexer.py                  (Fase 1: Analisis Leksikal)
    ├── parser.py                 (Fase 2: Analisis Sintaksis)
    ├── ast_nodes.py              (Struktur AST)
    ├── semantic.py               (Fase 3: Analisis Semantik)
    ├── optimizer.py              (Fase 4: Optimasi Kode)
    ├── code_generator.py         (Fase 5: Generasi Kode)
    └── compiler.py               (Pipeline utama + CLI)
```

Pikeun dokumentasi lengkep ngeunaan grammar, kosakata, jeung arsitéktur kompiler, mangga tingali `DOKUMENTASI.md`.

---
.venv\Scripts\activate.bat
## 5. Conto Kode Bahasa Sunda

```sunda
// Conto basa murni Sunda — teu aya 'print' atawa 'bool'
angka i = 0
benerteu aya_kapendak = salah

salilana (i < 5) {
    caritakeun(i)
    i += 1
}
```

Jalankeun jeung: `python jalankeun.py conto.sunda`

---

## 6. Pamungkas: Lamun Aya Kasalahan

| Kasalahan | Solusi |
|---|---|
| `ImportError: attempted relative import...` | Anjeun jalankeun file di jero `sunda_compiler/` sacara langsung. Jalankeun `jalankeun.py` ti folder ieu wungkul. |
| `'sunda' is not recognized...` | Command `sunda` ngan sadia sanggeus instalasi pip (Bagian 3) suksés. Maké `python jalankeun.py` wungkul (Bagian 2). |
| `python is not recognized...` | Python can kainstal atawa can aya di PATH. Mangga instal ti python.org, pastikeun "Add to PATH" dipariksa. |
| Kasalahan waktu `pip install` | Skip installer pip, maké `python jalankeun.py` wungkul — teu kudu instalasi nanaon. |
