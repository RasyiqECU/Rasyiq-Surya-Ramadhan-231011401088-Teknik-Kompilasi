"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: COMPILER (Titik Utama)
  
  Pipeline:
    Kode Sumber → Lexer → Parser → AST → Semantic Analisis
                → Optimasi → Code Generation → Python Output
=============================================================
"""

import sys
import os
import traceback

from .lexer import Lexer
from .parser import Parser
from .semantic import AnalisSemantik
from .optimizer import Optimizer
from .code_generator import GeneratorKode


VERSI = "1.0.0"

SPANDUK = r"""
╔══════════════════════════════════════════════════════════╗
║        KOMPILER MINI BAHASA SUNDA  v{}                ║
║  Ngahasilkeun kode Python tina program Bahasa Sunda      ║
╚══════════════════════════════════════════════════════════╝
""".format(VERSI)


class Compiler:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.kasalahan: list = []

    def kompil(self, kode_sumber: str, ngaran_file: str = "<stdin>") -> str | None:
        print(SPANDUK)
        print(f"  Ngahasilkeun: {ngaran_file}")
        print("="*60)

        # ─── FASE 1: LEXER ──────────────────────────────────
        print("\n▶ FASE 1: ANALISIS LEKSIKAL (LEXER)")
        lexer = Lexer(kode_sumber)
        tokens = lexer.tokenisasi()

        if lexer.aya_kasalahan():
            lexer.tampilkeun_kasalahan()
            return None

        if self.verbose:
            lexer.tampilkeun_tokens()

        print(f"  ✓ {len(tokens)-1} token ditemukan")

        # ─── FASE 2: PARSER ─────────────────────────────────
        print("\n▶ FASE 2: ANALISIS SINTAKSIS (PARSER)")
        parser = Parser(tokens)
        ast = parser.parse()

        if parser.aya_kasalahan():
            parser.tampilkeun_kasalahan()
            return None

        print(f"  ✓ AST dihasilkeun ({len(ast.awakna)} statement)")

        if self.verbose:
            print("\n  ABSTRACT SYNTAX TREE:")
            print("  " + "-"*55)
            print(ast.tampilkeun(2))
            print("  " + "-"*55)

        # ─── FASE 3: ANALISIS SEMANTIK ──────────────────────
        print("\n▶ FASE 3: ANALISIS SEMANTIK")
        analisis = AnalisSemantik(ast)
        hasil_semantik = analisis.analisis()

        if self.verbose:
            analisis.tampilkeun_hasil()

        if not hasil_semantik:
            print("  ✗ Kompilasi dieureunkeun ku kasalahan semantik.")
            return None

        print("  ✓ Teu aya kasalahan semantik")

        # ─── FASE 4: OPTIMASI ───────────────────────────────
        print("\n▶ FASE 4: OPTIMASI KODE")
        optimizer = Optimizer(ast)
        ast_dioptimasi = optimizer.optimasi()

        # ─── FASE 5: GENERASI KODE ──────────────────────────
        print("\n▶ FASE 5: GENERASI KODE PYTHON")
        generator = GeneratorKode(ast_dioptimasi)
        kode_python = generator.tampilkeun_kode()

        print("\n" + "="*60)
        print("  ✓ KOMPILASI SUKSÉS!")
        print("="*60)
        return kode_python

    def jalankeun(self, kode_sumber: str, ngaran_file: str = "<stdin>") -> bool:
        """Kompil jeung jalankeun kode Sunda"""
        kode_python = self.kompil(kode_sumber, ngaran_file)
        if kode_python is None:
            return False

        print("\n▶ FASE 6: NGAJALANKEUN KODE")
        print("="*60)
        print("  OUTPUT:")
        print("  " + "-"*55)
        try:
            exec(kode_python, {})
            print("  " + "-"*55)
            print("  ✓ Program réngsé tanpa kasalahan")
            return True
        except Exception as e:
            print(f"\n  ✗ Runtime Error: {e}")
            traceback.print_exc()
            return False


# ─── CONTOH PROGRAM DEMO ─────────────────────────────────────
DEMO_1_FIBONACCI = """
// Program Fibonacci dina Bahasa Sunda
// =====================================

nyieun fibonacci(n) {
    pami (n <= 1) {
        balikan n;
    }
    balikan fibonacci(n - 1) + fibonacci(n - 2);
}

angka hasil = fibonacci(10);
cetak("Fibonacci ka-10 nyaéta:", hasil);

cetak("Deret Fibonacci:");
angka i = 0;
salila (i < 10) {
    cetak(fibonacci(i));
    i = i + 1;
}
"""

DEMO_2_TIPE_DATA = """
// Demo Tipe Data Bahasa Sunda
// ===========================

angka umur = 20;
tulisan ngaran = "Asep Rohimat";
desimal tinggi = 1.75;
angka_bool = bener;

cetak("Nami:", ngaran);
cetak("Umur:", umur, "taun");
cetak("Tinggi:", tinggi, "méter");

// Operasi aritmatika
angka a = 10;
angka b = 3;
cetak("Tambah:", a + b);
cetak("Kurang:", a - b);
cetak("Kali:", a * b);
cetak("Bagi:", a / b);
cetak("Sisa bagi:", a % b);
"""

DEMO_3_KONDISI_LOOP = """
// Demo Kondisi jeung Loop Bahasa Sunda
// ======================================

nyieun cek_genap(n) {
    pami (n % 2 == 0) {
        balikan bener;
    }
    silihna {
        balikan salah;
    }
}

// Loop jeung kondisi
angka i = 1;
salila (i <= 20) {
    pami (cek_genap(i)) {
        cetak(i, "bilangan genap");
    } tapi_pami (i % 3 == 0) {
        cetak(i, "bisa dibagi 3");
    } silihna {
        cetak(i, "ganjil");
    }
    i = i + 1;
}
"""

DEMO_4_DAPTAR = """
// Demo Daptar (Array) Bahasa Sunda
// ==================================

daptar bilangan = [10, 20, 30, 40, 50];
cetak("Elemen kahiji:", bilangan[0]);
cetak("Elemen ka-3:", bilangan[2]);

// Fungsi ngitung jumlah daptar
nyieun jumlahkeun(arr, panjang) {
    angka total = 0;
    angka idx = 0;
    salila (idx < panjang) {
        total = total + arr[idx];
        idx = idx + 1;
    }
    balikan total;
}

angka total = jumlahkeun(bilangan, 5);
cetak("Jumlah sadaya elemen:", total);
"""

DEMO_5_REKURSIF = """
// Demo Fungsi Rekursif - Faktorial
// ==================================

nyieun faktorial(n) {
    pami (n <= 1) {
        balikan 1;
    }
    balikan n * faktorial(n - 1);
}

// Test faktorial
angka i = 1;
salila (i <= 10) {
    cetak(i, "! =", faktorial(i));
    i = i + 1;
}
"""


def main():
    # Pilih demo
    demos = {
        '1': ('Fibonacci', DEMO_1_FIBONACCI),
        '2': ('Tipe Data', DEMO_2_TIPE_DATA),
        '3': ('Kondisi & Loop', DEMO_3_KONDISI_LOOP),
        '4': ('Daptar/Array', DEMO_4_DAPTAR),
        '5': ('Faktorial Rekursif', DEMO_5_REKURSIF),
    }

    # Cek argumen command line
    if len(sys.argv) > 1:
        argumen = sys.argv[1]

        if argumen in ('--bantuan', '--help', '-h'):
            print(SPANDUK)
            print("Cara pamakéan:")
            print("  sunda                     Mode interaktif (pilih demo)")
            print("  sunda nama_file.sunda     Ngajalankeun file Bahasa Sunda")
            print("  sunda 1-5                 Ngajalankeun demo bawaan (1=Fibonacci, dst.)")
            print("  sunda --versi             Tampilkeun vérsi kompiler")
            print("  sunda --bantuan           Tampilkeun pesen ieu")
            print()
            print("Conto:")
            print("  sunda conto.sunda")
            return

        if argumen in ('--versi', '--version', '-v'):
            print(f"Kompiler Mini Bahasa Sunda v{VERSI}")
            return

        if argumen.endswith('.sunda'):
            try:
                with open(argumen, 'r', encoding='utf-8') as f:
                    kode = f.read()
                compiler = Compiler(verbose=True)
                compiler.jalankeun(kode, argumen)
                return
            except FileNotFoundError:
                print(f"File '{argumen}' teu kapendak!")
                return

        if argumen in demos:
            pilihan = argumen
        else:
            pilihan = '1'
    else:
        # Interactive
        print(SPANDUK)
        print("Pilih Program Demo:")
        for k, (nama, _) in demos.items():
            print(f"  [{k}] {nama}")
        print("  [6] Tulis kode sorangan")
        print()
        pilihan = input("Pilihan (1-6): ").strip() or '1'

    if pilihan == '6':
        print("\nTulis kode Bahasa Sunda (ketik 'RÉNGSÉ' dina baris kosong pikeun réngsé):")
        baris = []
        while True:
            try:
                baris_inp = input()
                if baris_inp.strip().upper() == 'RÉNGSÉ':
                    break
                baris.append(baris_inp)
            except EOFError:
                break
        kode = "\n".join(baris)
        nama = "kode_custom"
    elif pilihan in demos:
        nama, kode = demos[pilihan]
        print(f"\nNgajalankeun demo: {nama}")
        print("\nKode Sumber Bahasa Sunda:")
        print("-" * 60)
        for i, baris in enumerate(kode.strip().split('\n'), 1):
            print(f"  {i:3} | {baris}")
        print("-" * 60)
    else:
        nama, kode = demos['1']

    compiler = Compiler(verbose=True)
    compiler.jalankeun(kode, f"demo_{nama}.sunda")


if __name__ == '__main__':
    main()
