"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: TESTS (Uji Coba Lengkap)
  Nguji sadaya komponén kompiler
=============================================================
Test ieu bisa dijalankeun TANPA pip install, sami jeung jalankeun.py.
"""

import sys
import io
import os
import threading
from contextlib import redirect_stdout

# Tambahkeun folder indung (root proyék) kana sys.path sangkan
# 'sunda_compiler' bisa diimpor tanpa kudu pip install heula.
_FOLDER_INDUNG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _FOLDER_INDUNG not in sys.path:
    sys.path.insert(0, _FOLDER_INDUNG)

from sunda_compiler.lexer import Lexer, Token
from sunda_compiler.parser import Parser
from sunda_compiler.semantic import AnalisSemantik
from sunda_compiler.optimizer import Optimizer
from sunda_compiler.code_generator import GeneratorKode
from sunda_compiler.compiler import Compiler


class TimeoutException(Exception):
    pass


def jalankeun_dgn_wates_waktu(fungsi, detik=5):
    """Jalankeun fungsi jeung wates waktu sangkan infinite loop teu
    nyababkeun test suite hang tanpa wates. Ngagunakeun threading
    (lain signal.SIGALRM) sangkan bisa jalan di Windows ogé, sabab
    SIGALRM ngan aya di Unix/Linux/macOS."""
    hasil = {}
    kasalahan = {}

    def target():
        try:
            hasil['nilai'] = fungsi()
        except BaseException as e:
            kasalahan['nilai'] = e

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(timeout=detik)

    if thread.is_alive():
        # Thread masih jalan saatos wates waktu — kamungkinan infinite loop.
        # Catetan: thread daemon teu bisa dipaksa eureun di Python, tapi
        # sabab daemon=True, program utama tetep bisa lanjut/kaluar.
        raise TimeoutException(
            f"Parser/compiler hang ngaliwatan wates waktu ({detik} detik)"
        )

    if 'nilai' in kasalahan:
        raise kasalahan['nilai']

    return hasil.get('nilai')


def jalankeun_tes(ngaran: str, kode: str, output_diharepkeun: list = None,
                  harus_gagal: bool = False) -> bool:
    """Jalankeun hiji tes jeung cék hasilna"""
    print(f"\n{'='*50}")
    print(f"TES: {ngaran}")
    print(f"{'='*50}")

    compiler = Compiler(verbose=False)

    # Tangkap output
    f = io.StringIO()
    try:
        with redirect_stdout(f):
            kode_python = jalankeun_dgn_wates_waktu(
                lambda: compiler.kompil(kode, ngaran), detik=5
            )

        if harus_gagal:
            if kode_python is None:
                print(f"  ✓ Gagal sakumaha diharepkeun")
                return True
            else:
                print(f"  ✗ Diharepkeun gagal tapi suksés")
                return False

        if kode_python is None:
            print(f"  ✗ Kompilasi gagal")
            output = f.getvalue()
            if output:
                print(f"  Output: {output}")
            return False

        # Jalankeun
        output_captured = io.StringIO()
        with redirect_stdout(output_captured):
            try:
                exec(kode_python, {})
            except Exception as e:
                print(f"  ✗ Runtime error: {e}")
                return False

        output = output_captured.getvalue().strip()
        output_baris = [b.strip() for b in output.split('\n') if b.strip()]

        if output_diharepkeun is not None:
            suksés = True
            for i, (hasil, diharepkeun) in enumerate(
                    zip(output_baris, output_diharepkeun)):
                if str(diharepkeun) not in hasil:
                    print(f"  ✗ Baris {i+1}: diharepkeun '{diharepkeun}', meunang '{hasil}'")
                    suksés = False

            if suksés:
                print(f"  ✓ SUKSÉS - Output cocog!")
                print(f"  Output: {output_baris}")
            return suksés
        else:
            print(f"  ✓ SUKSÉS - Kompilasi jeung eksekusi bener")
            if output:
                print(f"  Output: {output_baris}")
            return True

    except TimeoutException as e:
        print(f"  ✗ HANG/INFINITE LOOP: {e}")
        return False
    except Exception as e:
        print(f"  ✗ Exception: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    print("\n" + "="*60)
    print("  NGAJALANKEUN SADAYA UJI COBA")
    print("  Kompiler Mini Bahasa Sunda")
    print("="*60)

    hasil = []

    # ── TES 1: LEXER DASAR ──────────────────────────────────
    print("\n\n[ KELOMPOK 1: UJI LEXER ]")
    kode = 'angka x = 42;'
    lexer = Lexer(kode)
    tokens = lexer.tokenisasi()
    tipe_tokens = [t.tipe for t in tokens if t.tipe != 'EOF']
    diharepkeun = ['DATATYPE_INT', 'PANANDA', 'EUSIAN', 'NOMER', 'TITIK_KOMA']
    ok = tipe_tokens == diharepkeun
    print(f"\nTes Lexer Dasar: {'✓ SUKSÉS' if ok else '✗ GAGAL'}")
    if not ok:
        print(f"  Diharepkeun: {diharepkeun}")
        print(f"  Meunang:    {tipe_tokens}")
    hasil.append(('Lexer Dasar', ok))

    # Tes keywords
    kode2 = 'nyieun pami salila pikan balikan jeung atawa lain'
    lexer2 = Lexer(kode2)
    tokens2 = lexer2.tokenisasi()
    tipe2 = [t.tipe for t in tokens2 if t.tipe != 'EOF']
    diharepkeun2 = ['NYIEUN_FUNGSI','PAMI','SALILA','PIKAN',
                    'BALIKAN','JEUNG','ATAWA','LAIN']
    ok2 = tipe2 == diharepkeun2
    print(f"Tes Lexer Keywords: {'✓ SUKSÉS' if ok2 else '✗ GAGAL'}")
    hasil.append(('Lexer Keywords', ok2))

    # Tes operator
    kode3 = '== != <= >= < > + - * / %'
    lexer3 = Lexer(kode3)
    tokens3 = lexer3.tokenisasi()
    tipe3 = [t.tipe for t in tokens3 if t.tipe != 'EOF']
    diharepkeun3 = ['SAMI_SARENG','BENTEN_SARENG','ALIT_SAMI','AGEN_SAMI',
                    'LANGKUNG_ALIT','LANGKUNG_AGEN',
                    'TAMBAH','KURANG','KALI','BAGI','SISA_BAGI']
    ok3 = tipe3 == diharepkeun3
    print(f"Tes Lexer Operator: {'✓ SUKSÉS' if ok3 else '✗ GAGAL'}")
    hasil.append(('Lexer Operator', ok3))

    # Tes string types
    kode4 = '"halo" \'dunya\' f"x={x}" r"raw" """multi"""'
    lexer4 = Lexer(kode4)
    tokens4 = lexer4.tokenisasi()
    tipe4 = [t.tipe for t in tokens4 if t.tipe != 'EOF']
    ok4 = 'TULISAN_GANDA' in tipe4 and 'FSTRING_GANDA' in tipe4
    print(f"Tes Lexer String: {'✓ SUKSÉS' if ok4 else '✗ GAGAL'}")
    hasil.append(('Lexer String', ok4))

    # ── TES 2: PARSER ──────────────────────────────────────
    print("\n\n[ KELOMPOK 2: UJI PARSER ]")

    ok = jalankeun_tes(
        "Parser - Deklarasi Variabel",
        'angka x = 10; tulisan nama = "Sunda";',
        output_diharepkeun=None
    )
    hasil.append(('Parser Deklarasi', ok))

    ok = jalankeun_tes(
        "Parser - Fungsi Sederhana",
        '''
        nyieun tambah(a, b) {
            balikan a + b;
        }
        angka hasil = tambah(3, 4);
        cetak(hasil);
        ''',
        output_diharepkeun=['7']
    )
    hasil.append(('Parser Fungsi', ok))

    ok = jalankeun_tes(
        "Parser - Kondisi pami/tapi_pami/silihna",
        '''
        angka n = 15;
        pami (n > 20) {
            cetak("ageung");
        } tapi_pami (n > 10) {
            cetak("sedeng");
        } silihna {
            cetak("alit");
        }
        ''',
        output_diharepkeun=['sedeng']
    )
    hasil.append(('Parser Kondisi', ok))

    ok = jalankeun_tes(
        "Parser - Loop salila",
        '''
        angka i = 0;
        angka total = 0;
        salila (i < 5) {
            total = total + i;
            i = i + 1;
        }
        cetak(total);
        ''',
        output_diharepkeun=['10']
    )
    hasil.append(('Parser Loop', ok))

    # ── TES 3: SEMANTIC ─────────────────────────────────────
    print("\n\n[ KELOMPOK 3: UJI ANALISIS SEMANTIK ]")

    # Variabel teu dideklarasi harus gagal
    kode_salah = 'cetak(variabel_teu_aya);'
    lexer_s = Lexer(kode_salah)
    tokens_s = lexer_s.tokenisasi()
    parser_s = Parser(tokens_s)
    ast_s = parser_s.parse()
    analisis_s = AnalisSemantik(ast_s)
    analisis_s.analisis()
    ok = analisis_s.aya_kasalahan()
    print(f"\nTes Semantic - Variabel teu dideklarasi: {'✓ SUKSÉS' if ok else '✗ GAGAL'}")
    hasil.append(('Semantic Variabel Teu Dideklarasi', ok))

    # Fungsi teu dideklarasi harus gagal
    kode_f = 'fungsi_teu_aya(10);'
    lexer_f = Lexer(kode_f)
    tokens_f = lexer_f.tokenisasi()
    parser_f = Parser(tokens_f)
    ast_f = parser_f.parse()
    analisis_f = AnalisSemantik(ast_f)
    analisis_f.analisis()
    ok_f = analisis_f.aya_kasalahan()
    print(f"Tes Semantic - Fungsi teu dideklarasi: {'✓ SUKSÉS' if ok_f else '✗ GAGAL'}")
    hasil.append(('Semantic Fungsi Teu Dideklarasi', ok_f))

    # ── TES 4: OPTIMIZER ────────────────────────────────────
    print("\n\n[ KELOMPOK 4: UJI OPTIMASI ]")

    # Constant folding
    kode_opt = 'angka x = 2 + 3 * 4; cetak(x);'
    lexer_o = Lexer(kode_opt)
    tokens_o = lexer_o.tokenisasi()
    parser_o = Parser(tokens_o)
    ast_o = parser_o.parse()
    optimizer = Optimizer(ast_o)
    ast_opt = optimizer.optimasi()
    ok_opt = optimizer.itungan_optimasi > 0
    print(f"\nTes Optimizer - Constant Folding: {'✓ SUKSÉS' if ok_opt else '✗ GAGAL'}")
    print(f"  ({optimizer.itungan_optimasi} optimasi diterapkeun)")
    hasil.append(('Optimizer Constant Folding', ok_opt))

    # Dead code elimination
    kode_dead = '''
    pami (salah) {
        cetak("teu bakal dijalankeun");
    } silihna {
        cetak("ieu anu dijalankeun");
    }
    '''
    ok = jalankeun_tes(
        "Optimizer - Dead Code Elimination",
        kode_dead,
        output_diharepkeun=['ieu anu dijalankeun']
    )
    hasil.append(('Optimizer Dead Code', ok))

    # ── TES 5: CODE GENERATION ──────────────────────────────
    print("\n\n[ KELOMPOK 5: UJI GENERASI KODE ]")

    ok = jalankeun_tes(
        "CodeGen - Fibonacci",
        '''
        nyieun fib(n) {
            pami (n <= 1) { balikan n; }
            balikan fib(n-1) + fib(n-2);
        }
        cetak(fib(10));
        ''',
        output_diharepkeun=['55']
    )
    hasil.append(('CodeGen Fibonacci', ok))

    ok = jalankeun_tes(
        "CodeGen - Faktorial",
        '''
        nyieun faktorial(n) {
            pami (n <= 1) { balikan 1; }
            balikan n * faktorial(n - 1);
        }
        cetak(faktorial(5));
        cetak(faktorial(10));
        ''',
        output_diharepkeun=['120', '3628800']
    )
    hasil.append(('CodeGen Faktorial', ok))

    ok = jalankeun_tes(
        "CodeGen - Daptar/Array",
        '''
        daptar bilangan = [1, 2, 3, 4, 5];
        cetak(bilangan[0]);
        cetak(bilangan[4]);
        ''',
        output_diharepkeun=['1', '5']
    )
    hasil.append(('CodeGen Daptar', ok))

    ok = jalankeun_tes(
        "CodeGen - Operasi String",
        '''
        tulisan salam = "Wilujeng";
        tulisan sasaran = "Sumping";
        cetak(salam);
        cetak(sasaran);
        ''',
        output_diharepkeun=['Wilujeng', 'Sumping']
    )
    hasil.append(('CodeGen String', ok))

    ok = jalankeun_tes(
        "CodeGen - Loop pikan",
        '''
        nyieun jumlah(arr, n) {
            angka total = 0;
            angka i = 0;
            salila (i < n) {
                total = total + arr[i];
                i = i + 1;
            }
            balikan total;
        }
        daptar bilangan = [10, 20, 30, 40, 50];
        angka hasil = jumlah(bilangan, 5);
        cetak(hasil);
        ''',
        output_diharepkeun=['150']
    )
    hasil.append(('CodeGen Loop+Array', ok))

    ok = jalankeun_tes(
        "CodeGen - Nested fungsi",
        '''
        nyieun kuadrat(n) {
            balikan n * n;
        }
        nyieun jumlah_kuadrat(a, b) {
            balikan kuadrat(a) + kuadrat(b);
        }
        cetak(jumlah_kuadrat(3, 4));
        ''',
        output_diharepkeun=['25']
    )
    hasil.append(('CodeGen Nested Fungsi', ok))

    ok = jalankeun_tes(
        "CodeGen - Boolean & Logika",
        '''
        angka a = 5;
        angka b = 10;
        pami (a < b jeung b > 0) {
            cetak("bener");
        } silihna {
            cetak("salah");
        }
        ''',
        output_diharepkeun=['bener']
    )
    hasil.append(('CodeGen Boolean Logika', ok))

    # ── TES 6: KASUS LAPORAN PANGGUNA (C-style for, parameter bertipe) ──
    print("\n\n[ KELOMPOK 6: UJI KASUS LAPORAN PANGGUNA ]")

    ok = jalankeun_tes(
        "Pikan Gaya-C - Loop 3 bagian",
        '''
        angka i = 0
        pikan (i = 1; i <= 5; i = i + 1) {
            angka hasil_kali = i * 2
            cetak(hasil_kali)
        }
        ''',
        output_diharepkeun=['2', '4', '6', '8', '10']
    )
    hasil.append(('Pikan Gaya-C', ok))

    ok = jalankeun_tes(
        "Parameter Fungsi Bertipe",
        '''
        nyieun pariksa_akses(angka umur, angka kuota) {
            pami (umur >= 17 jeung kuota > 0) {
                balikan 1
            } silihna {
                balikan 0
            }
        }
        angka hasil = pariksa_akses(20, 5)
        cetak(hasil)
        ''',
        output_diharepkeun=['1']
    )
    hasil.append(('Parameter Fungsi Bertipe', ok))

    ok = jalankeun_tes(
        "Program Beasiswa Lengkep (Rekursif + Nested If)",
        '''
        nyieun hitung_bonus_prestasi(angka jumlah_sertifikat) {
            pami (jumlah_sertifikat == 0) {
                balikan 0
            } silihna {
                balikan 5 + hitung_bonus_prestasi(jumlah_sertifikat - 1)
            }
        }
        angka nilai_ipk = 3
        angka panghasilan_kolot = 4000000
        angka sertifikat_juara = 3
        angka poin_prestasi = hitung_bonus_prestasi(sertifikat_juara)
        pami (nilai_ipk >= 3 jeung panghasilan_kolot <= 5000000) {
            angka skor_akhir = (nilai_ipk * 20) + poin_prestasi
            cetak(skor_akhir)
            pami (skor_akhir >= 75) {
                cetak("LULUS UTAMA")
            } silihna {
                cetak("LULUS CADANGAN")
            }
        } silihna {
            cetak("TEU LULUS")
        }
        ''',
        output_diharepkeun=['75', 'LULUS UTAMA']
    )
    hasil.append(('Program Beasiswa Lengkep', ok))

    # ── TES 7: COMPOUND ASSIGNMENT, CETAK TANPA KURUNG, PANGKAT ──
    print("\n\n[ KELOMPOK 7: UJI COMPOUND ASSIGNMENT & SINTAKSIS FLEKSIBEL ]")

    ok = jalankeun_tes(
        "Compound Assignment -= jeung Diskon Toko",
        '''
        angka total_belanja = 125000
        angka diskon = 0
        benerteu meunang_potongan = salah
        pami (total_belanja >= 100000) {
            meunang_potongan = bener
            diskon = 25000
        }
        total_belanja -= diskon
        pami (meunang_potongan == bener) {
            cetak f"Totalna: {total_belanja}"
        } silihna {
            cetak f"Bayar: {total_belanja}"
        }
        ''',
        output_diharepkeun=['100000']
    )
    hasil.append(('Compound Assignment -=', ok))

    ok = jalankeun_tes(
        "Cetak/Tampilkeun Tanpa Kurung + Eureun",
        '''
        angka nomor = 1
        salila (nomor <= 10) {
            pami (nomor == 5) {
                tampilkeun "Ketemu!"
                eureun
            }
            tampilkeun f"Angka: {nomor}"
            nomor += 1
        }
        ''',
        output_diharepkeun=['Angka: 1', 'Angka: 2', 'Angka: 3', 'Angka: 4', 'Ketemu!']
    )
    hasil.append(('Cetak Tanpa Kurung + Eureun', ok))

    ok = jalankeun_tes(
        "Operator Pangkat ** dina Fungsi",
        '''
        nyieun ngitung_kuadrat(angka basis) {
            angka hasil = basis ** 2
            balikan hasil
        }
        angka angka_input = 7
        angka hasil_kuadrat = ngitung_kuadrat(angka_input)
        cetak f"Hasil: {hasil_kuadrat}"
        ''',
        output_diharepkeun=['49']
    )
    hasil.append(('Operator Pangkat **', ok))

    ok = jalankeun_tes(
        "Compound Assignment Lengkep (+=, -=, *=, /=)",
        '''
        angka a = 10
        a += 5
        cetak(a)
        a -= 3
        cetak(a)
        a *= 2
        cetak(a)
        a /= 4
        cetak(a)
        ''',
        output_diharepkeun=['15', '12', '24', '6']
    )
    hasil.append(('Compound Assignment Lengkep', ok))

    # ── TES 8: PASTIKEUN BASA MURNI SUNDA (LAIN BASA GLOBAL) ──
    print("\n\n[ KELOMPOK 8: UJI BASA MURNI SUNDA (TOLAK KECAP GLOBAL) ]")

    ok = jalankeun_tes(
        "Tolak 'print' (basa Inggris) — kudu ditolak",
        '''
        angka x = 5
        print(x)
        ''',
        harus_gagal=True
    )
    hasil.append(("Tolak 'print' (basa Inggris)", ok))

    ok = jalankeun_tes(
        "Tolak 'bool' (basa Inggris) — kudu ditolak",
        '''
        bool status = bener
        ''',
        harus_gagal=True
    )
    hasil.append(("Tolak 'bool' (basa Inggris)", ok))

    ok = jalankeun_tes(
        "Cetak/Tampilkeun (murni Sunda) tetep gawé",
        '''
        angka x = 10
        cetak(x)
        tampilkeun x
        ''',
        output_diharepkeun=['10', '10']
    )
    hasil.append(('Cetak/Tampilkeun murni Sunda', ok))

    ok = jalankeun_tes(
        "Tipe Data Murni Sunda (angka, tulisan, desimal, benerteu, daptar)",
        '''
        angka a = 1
        tulisan b = "halo"
        desimal c = 1.5
        benerteu d = bener
        daptar e = [1, 2, 3]
        cetak(a)
        cetak(b)
        cetak(c)
        cetak(d)
        cetak(e[0])
        ''',
        output_diharepkeun=['1', 'halo', '1.5', 'True', '1']
    )
    hasil.append(('Tipe Data Murni Sunda', ok))

    ok = jalankeun_tes(
        "Sinonim Dialek Wewengkon Kuningan-Cilimus (salilana, caritakeun)",
        '''
        angka i = 0
        salilana (i < 3) {
            caritakeun(i)
            i = i + 1
        }
        ''',
        output_diharepkeun=['0', '1', '2']
    )
    hasil.append(('Sinonim Dialek Kuningan-Cilimus', ok))

    # ── RESUME ──────────────────────────────────────────────
    print("\n\n" + "="*60)
    print("  RESUME HASIL UJI COBA")
    print("="*60)
    jumlah_suksés = sum(1 for _, ok in hasil if ok)
    jumlah_total = len(hasil)
    persen = (jumlah_suksés / jumlah_total) * 100

    print(f"\n  {'TES':<40} {'HASIL'}")
    print(f"  {'-'*50}")
    for nama, ok in hasil:
        status = "✓ SUKSÉS" if ok else "✗ GAGAL"
        print(f"  {nama:<40} {status}")

    print(f"\n  {'-'*50}")
    print(f"  Total: {jumlah_suksés}/{jumlah_total} suksés ({persen:.1f}%)")

    if jumlah_suksés == jumlah_total:
        print("\n  🎉 SADAYA TES SUKSÉS!")
    else:
        print(f"\n  ⚠ {jumlah_total - jumlah_suksés} tes gagal")

    print("="*60)
    return jumlah_suksés == jumlah_total


if __name__ == '__main__':
    suksés = run_all_tests()
    sys.exit(0 if suksés else 1)
