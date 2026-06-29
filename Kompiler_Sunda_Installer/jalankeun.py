#!/usr/bin/env python3
"""
=============================================================
  KOMPILER MINI BAHASA SUNDA — JALANKEUN LANGSUNG
  Script ieu BISA DIJALANKEUN LANGSUNG tanpa kudu nginstal
  nanaon heula (teu kudu pip install, teu kudu installer).
=============================================================

CARA PAMAKÉAN (ti Command Prompt / Terminal):

    python jalankeun.py                     -> mode interaktif
    python jalankeun.py conto.sunda         -> ngajalankeun file
    python jalankeun.py 1                   -> demo bawaan #1

CATETAN: Ulah jalankeun file di jero folder 'sunda_compiler/'
sacara langsung (sapertos 'python sunda_compiler/compiler.py').
Éta moal jalan sabab ngagunakeun relative import anu ngan bisa
jalan lamun diaksés sacara package. Jalankeun file IEU wungkul,
nu nangtukeun path-na sorangan saméméh ngimpor modul.
"""

import sys
import os

# Tambahkeun folder ieu kana sys.path sangkan 'sunda_compiler'
# bisa diimpor salaku package, tanpa kudu nginstal heula.
_FOLDER_IEU = os.path.dirname(os.path.abspath(__file__))
if _FOLDER_IEU not in sys.path:
    sys.path.insert(0, _FOLDER_IEU)

from sunda_compiler.compiler import main

if __name__ == "__main__":
    main()
