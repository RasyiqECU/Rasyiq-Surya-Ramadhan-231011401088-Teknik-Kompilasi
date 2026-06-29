"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: SEMANTIC ANALYSIS (Analisis Semantik)
  Marios AST pikeun kasalahan semantik:
  - Tipe data check
  - Variabel geus dideklarasi/teu
  - Fungsi aya/teu
=============================================================
"""

from typing import Dict, List, Optional, Any
from .ast_nodes import *


class TabelSimbol:
    """Struktur pikeun nyimpen info variabel jeung fungsi"""

    def __init__(self, indung=None):
        self.simbol: Dict[str, Dict] = {}
        self.indung: Optional['TabelSimbol'] = indung

    def setel(self, ngaran: str, tipe: str, nilai: Any = None):
        self.simbol[ngaran] = {'tipe': tipe, 'nilai': nilai}

    def pilarian(self, ngaran: str) -> Optional[Dict]:
        if ngaran in self.simbol:
            return self.simbol[ngaran]
        if self.indung:
            return self.indung.pilarian(ngaran)
        return None

    def __repr__(self):
        return f"TabelSimbol({list(self.simbol.keys())})"


class AnalisSemantik:
    # Fungsi bawaan (built-in) anu salawasna aya, teu kudu didéklarasi heula
    # Catetan: 'print' (basa Inggris) dihapus sangkan basa ieu murni Sunda —
    # 'cetak' jeung 'tampilkeun' geus jadi token husus (CETAK/TAMPILKEUN) di
    # lexer, sahingga teu butuh deui alias fungsi 'print'.
    FUNGSI_BAWAAN = {
        'panjang', 'jenis', 'wengku', 'leuwih_loba', 'leuwih_saeutik',
        'jumlahna', 'runtuyan',
    }

    def __init__(self, ast: Program):
        self.ast = ast
        self.kasalahan: List[str] = []
        self.peringatan: List[str] = []
        self.tabel_global = TabelSimbol()
        self.tabel_ayeuna = self.tabel_global
        self.di_dalam_fungsi = False
        self.di_dalam_loop = False
        self.fungsi_ayeuna: Optional[str] = None

        # Daptarkeun fungsi bawaan kana tabel global supados teu disebat
        # 'teu acan didéklarasi'
        for ngaran_bawaan in self.FUNGSI_BAWAAN:
            self.tabel_global.setel(ngaran_bawaan, 'fungsi_bawaan', None)

    def analisis(self):
        """Mimiti analisis semantik"""
        self._analisis_program(self.ast)
        return not self.aya_kasalahan()

    def _analisis_program(self, node: Program):
        for stmt in node.awakna:
            self._analisis_stmt(stmt)

    def _analisis_stmt(self, node: SimpulAST):
        if isinstance(node, StatementEusian):
            self._analisis_eusian(node)
        elif isinstance(node, DeklarasiFungsi):
            self._analisis_fungsi(node)
        elif isinstance(node, StatementPami):
            self._analisis_pami(node)
        elif isinstance(node, StatementSalila):
            self._analisis_salila(node)
        elif isinstance(node, StatementPikan):
            self._analisis_pikan(node)
        elif isinstance(node, StatementPikanC):
            self._analisis_pikan_c(node)
        elif isinstance(node, StatementBalikan):
            self._analisis_balikan(node)
        elif isinstance(node, StatementCetak):
            self._analisis_cetak(node)
        elif isinstance(node, StatementEkspresi):
            self._analisis_eksp(node.ekspresi)
        elif isinstance(node, (StatementEureun, StatementTeraskeun)):
            if not self.di_dalam_loop:
                self._tambah_kasalahan(
                    f"'{'eureun' if isinstance(node, StatementEureun) else 'teraskeun'}' "
                    f"ngan bisa digunakeun di jero loop"
                )

    def _analisis_eusian(self, node: StatementEusian):
        tipe_nilai = self._analisis_eksp(node.nilai)

        # Cek tipe data anu dideklarasi
        if node.tipe_data:
            tipe_diharepkeun = self._map_tipe(node.tipe_data)
            if tipe_nilai and tipe_nilai != tipe_diharepkeun and tipe_nilai != 'teu_kanyaho':
                self._tambah_kasalahan(
                    f"Tipe data teu cocog: '{node.ngaran}' diharepkeun '{tipe_diharepkeun}', "
                    f"tapi meunang '{tipe_nilai}'"
                )

        tipe_simbol = self._map_tipe(node.tipe_data) if node.tipe_data else (tipe_nilai or 'teu_kanyaho')
        self.tabel_ayeuna.setel(node.ngaran, tipe_simbol)

    def _analisis_fungsi(self, node: DeklarasiFungsi):
        if self.tabel_global.simbol.get(node.ngaran):
            self._tambah_kasalahan(f"Fungsi '{node.ngaran}' geus aya")

        self.tabel_global.setel(node.ngaran, 'fungsi', {'parameter': node.parameter})

        # Scope anyar pikeun fungsi
        tabel_lama = self.tabel_ayeuna
        di_dalam_fungsi_lama = self.di_dalam_fungsi
        fungsi_lama = self.fungsi_ayeuna

        self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)
        self.di_dalam_fungsi = True
        self.fungsi_ayeuna = node.ngaran

        # Daftarkeun parameter
        for param in node.parameter:
            self.tabel_ayeuna.setel(param, 'teu_kanyaho')

        for stmt in node.awak:
            self._analisis_stmt(stmt)

        self.tabel_ayeuna = tabel_lama
        self.di_dalam_fungsi = di_dalam_fungsi_lama
        self.fungsi_ayeuna = fungsi_lama

    def _analisis_pami(self, node: StatementPami):
        self._analisis_eksp(node.kaayaan)

        tabel_lama = self.tabel_ayeuna
        self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)
        for stmt in node.awak_leres:
            self._analisis_stmt(stmt)
        self.tabel_ayeuna = tabel_lama

        for cond, body in node.tapi_pami:
            self._analisis_eksp(cond)
            tabel_lama = self.tabel_ayeuna
            self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)
            for stmt in body:
                self._analisis_stmt(stmt)
            self.tabel_ayeuna = tabel_lama

        if node.awak_silihna:
            tabel_lama = self.tabel_ayeuna
            self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)
            for stmt in node.awak_silihna:
                self._analisis_stmt(stmt)
            self.tabel_ayeuna = tabel_lama

    def _analisis_salila(self, node: StatementSalila):
        self._analisis_eksp(node.kaayaan)
        loop_lama = self.di_dalam_loop
        self.di_dalam_loop = True

        tabel_lama = self.tabel_ayeuna
        self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)
        for stmt in node.awak:
            self._analisis_stmt(stmt)
        self.tabel_ayeuna = tabel_lama
        self.di_dalam_loop = loop_lama

    def _analisis_pikan(self, node: StatementPikan):
        tipe_iter = self._analisis_eksp(node.iterabel)
        loop_lama = self.di_dalam_loop
        self.di_dalam_loop = True

        tabel_lama = self.tabel_ayeuna
        self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)
        self.tabel_ayeuna.setel(node.pananda, 'teu_kanyaho')
        for stmt in node.awak:
            self._analisis_stmt(stmt)
        self.tabel_ayeuna = tabel_lama
        self.di_dalam_loop = loop_lama

    def _analisis_pikan_c(self, node: StatementPikanC):
        """Analisis pikeun pikan gaya-C: pikan (init; kaayaan; langkah) { ... }"""
        loop_lama = self.di_dalam_loop
        self.di_dalam_loop = True

        tabel_lama = self.tabel_ayeuna
        self.tabel_ayeuna = TabelSimbol(indung=tabel_lama)

        if node.inisialisasi:
            self._analisis_stmt(node.inisialisasi)
        self._analisis_eksp(node.kaayaan)
        if node.langkah:
            self._analisis_stmt(node.langkah)
        for stmt in node.awak:
            self._analisis_stmt(stmt)

        self.tabel_ayeuna = tabel_lama
        self.di_dalam_loop = loop_lama

    def _analisis_balikan(self, node: StatementBalikan):
        if not self.di_dalam_fungsi:
            self._tambah_kasalahan("'balikan' ngan bisa digunakeun di jero fungsi")
        if node.nilai:
            self._analisis_eksp(node.nilai)

    def _analisis_cetak(self, node: StatementCetak):
        for eksp in node.ekspresi:
            self._analisis_eksp(eksp)

    def _analisis_eksp(self, node: SimpulAST) -> Optional[str]:
        if isinstance(node, LiteralNomer):
            return 'desimal' if isinstance(node.nilai, float) else 'angka'

        if isinstance(node, LiteralTulisan):
            return 'tulisan'

        if isinstance(node, LiteralBool):
            return 'bool'

        if isinstance(node, LiteralKosong):
            return 'kosong'

        if isinstance(node, Pananda):
            info = self.tabel_ayeuna.pilarian(node.ngaran)
            if info is None:
                self._tambah_kasalahan(f"Variabel '{node.ngaran}' can't be found / teu acan dideklarasi")
                return 'teu_kanyaho'
            return info['tipe']

        if isinstance(node, EkspresiDua):
            tipe_k = self._analisis_eksp(node.kénca)
            tipe_t = self._analisis_eksp(node.katuhu)

            op = node.operator
            if op in ('==', '!=', '<', '>', '<=', '>=', 'jeung', 'atawa'):
                return 'bool'

            if op in ('+', '-', '*', '/', '%', '**'):
                if tipe_k == 'tulisan' and tipe_t == 'tulisan' and op == '+':
                    return 'tulisan'
                if tipe_k in ('angka', 'desimal') and tipe_t in ('angka', 'desimal'):
                    return 'desimal' if (tipe_k == 'desimal' or tipe_t == 'desimal') else 'angka'
                if tipe_k != 'teu_kanyaho' and tipe_t != 'teu_kanyaho':
                    self._tambah_kasalahan(
                        f"Operasi '{op}' teu bisa antara '{tipe_k}' jeung '{tipe_t}'"
                    )
            return 'teu_kanyaho'

        if isinstance(node, EkspresiSahiji):
            tipe = self._analisis_eksp(node.operan)
            if node.operator == 'lain':
                return 'bool'
            return tipe

        if isinstance(node, PanggilFungsi):
            info = self.tabel_global.pilarian(node.ngaran)
            if info is None:
                self._tambah_kasalahan(f"Fungsi '{node.ngaran}' can't be found / teu acan didéklarasi")
                return 'teu_kanyaho'

            # Fungsi bawaan (print, cetak, jsb.) narima sagala jumlah argumen
            if info['tipe'] == 'fungsi_bawaan':
                for arg in node.argumen:
                    self._analisis_eksp(arg)
                return 'teu_kanyaho'

            if info['tipe'] != 'fungsi':
                self._tambah_kasalahan(f"'{node.ngaran}' lain fungsi")
                return 'teu_kanyaho'

            params = info['nilai']['parameter'] if info['nilai'] else []
            if len(node.argumen) != len(params):
                self._tambah_kasalahan(
                    f"Fungsi '{node.ngaran}' butuh {len(params)} argumen, "
                    f"tapi meunang {len(node.argumen)}"
                )

            for arg in node.argumen:
                self._analisis_eksp(arg)
            return 'teu_kanyaho'

        if isinstance(node, EkspresiDaptar):
            for el in node.elemen:
                self._analisis_eksp(el)
            return 'daptar'

        if isinstance(node, AksesIndeks):
            tipe_obj = self._analisis_eksp(node.objek)
            self._analisis_eksp(node.indeks)
            return 'teu_kanyaho'

        if isinstance(node, StatementCetak):
            self._analisis_cetak(node)
            return 'kosong'

        return 'teu_kanyaho'

    def _map_tipe(self, tipe_token: Optional[str]) -> str:
        peta = {
            'DATATYPE_INT': 'angka',
            'DATATYPE_STR': 'tulisan',
            'DATATYPE_FLOAT': 'desimal',
            'DATATYPE_BOOL': 'bool',
            'DAPTAR': 'daptar',
        }
        return peta.get(tipe_token, 'teu_kanyaho')

    def _tambah_kasalahan(self, pesen: str):
        self.kasalahan.append(pesen)

    def aya_kasalahan(self) -> bool:
        return len(self.kasalahan) > 0

    def tampilkeun_hasil(self):
        print("\n" + "="*60)
        print("  HASIL ANALISIS SEMANTIK")
        print("="*60)
        print("\n  TABEL SIMBOL GLOBAL:")
        print(f"  {'NGARAN':<20} {'TIPE':<15}")
        print("  " + "-"*35)
        for ngaran, info in self.tabel_global.simbol.items():
            print(f"  {ngaran:<20} {info['tipe']:<15}")

        if self.kasalahan:
            print(f"\n  Aya {len(self.kasalahan)} kasalahan semantik:")
            for err in self.kasalahan:
                print(f"  ✗ {err}")
        else:
            print("\n  ✓ Teu aya kasalahan semantik!")

        if self.peringatan:
            print(f"\n  Peringatan ({len(self.peringatan)}):")
            for warn in self.peringatan:
                print(f"  ⚠ {warn}")
        print("="*60)
