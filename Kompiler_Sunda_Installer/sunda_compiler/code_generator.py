"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: CODE GENERATION (Generasi Kode)
  Ngubah AST jadi kode Python anu bisa dijalankeun
=============================================================
"""

from typing import List
from .ast_nodes import *


class GeneratorKode:
    def __init__(self, ast: Program):
        self.ast = ast
        self.kode_hasil: List[str] = []
        self.level_inden = 0
        self.kasalahan: List[str] = []

    def generate(self) -> str:
        """Hasilkeun kode Python tina AST"""
        # Header
        self.kode_hasil.append("# ====================================================")
        self.kode_hasil.append("# Kode dihasilkeun ku Kompiler Mini Bahasa Sunda")
        self.kode_hasil.append("# ====================================================")
        self.kode_hasil.append("")

        for stmt in self.ast.awakna:
            kode = self._gen_stmt(stmt)
            if kode:
                self.kode_hasil.append(kode)

        return "\n".join(self.kode_hasil)

    def _inden(self) -> str:
        return "    " * self.level_inden

    def _gen_stmt(self, node: SimpulAST) -> str:
        if isinstance(node, StatementEusian):
            return self._gen_eusian(node)
        if isinstance(node, DeklarasiFungsi):
            return self._gen_fungsi(node)
        if isinstance(node, StatementPami):
            return self._gen_pami(node)
        if isinstance(node, StatementSalila):
            return self._gen_salila(node)
        if isinstance(node, StatementPikan):
            return self._gen_pikan(node)
        if isinstance(node, StatementPikanC):
            return self._gen_pikan_c(node)
        if isinstance(node, StatementBalikan):
            return self._gen_balikan(node)
        if isinstance(node, StatementCetak):
            return self._gen_cetak(node)
        if isinstance(node, StatementEureun):
            return f"{self._inden()}break"
        if isinstance(node, StatementTeraskeun):
            return f"{self._inden()}continue"
        if isinstance(node, StatementEkspresi):
            return f"{self._inden()}{self._gen_eksp(node.ekspresi)}"
        if isinstance(node, Program):
            # Inline program (dari dead code elimination)
            lines = []
            for s in node.awakna:
                lines.append(self._gen_stmt(s))
            return "\n".join(lines)
        return f"{self._inden()}# [SIMPUL TEU DIKENAL: {type(node).__name__}]"

    def _gen_eusian(self, node: StatementEusian) -> str:
        nilai = self._gen_eksp(node.nilai)
        return f"{self._inden()}{node.ngaran} = {nilai}"

    def _gen_fungsi(self, node: DeklarasiFungsi) -> str:
        params = ", ".join(node.parameter)
        baris = [f"{self._inden()}def {node.ngaran}({params}):"]

        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1

        return "\n".join(baris)

    def _gen_pami(self, node: StatementPami) -> str:
        kaayaan = self._gen_eksp(node.kaayaan)
        baris = [f"{self._inden()}if {kaayaan}:"]

        self.level_inden += 1
        if node.awak_leres:
            for stmt in node.awak_leres:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1

        for cond, body in node.tapi_pami:
            cond_str = self._gen_eksp(cond)
            baris.append(f"{self._inden()}elif {cond_str}:")
            self.level_inden += 1
            for stmt in body:
                baris.append(self._gen_stmt(stmt))
            if not body:
                baris.append(f"{self._inden()}pass")
            self.level_inden -= 1

        if node.awak_silihna:
            baris.append(f"{self._inden()}else:")
            self.level_inden += 1
            for stmt in node.awak_silihna:
                baris.append(self._gen_stmt(stmt))
            self.level_inden -= 1

        return "\n".join(baris)

    def _gen_salila(self, node: StatementSalila) -> str:
        kaayaan = self._gen_eksp(node.kaayaan)
        baris = [f"{self._inden()}while {kaayaan}:"]
        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1
        return "\n".join(baris)

    def _gen_pikan(self, node: StatementPikan) -> str:
        iter_str = self._gen_eksp(node.iterabel)
        baris = [f"{self._inden()}for {node.pananda} in {iter_str}:"]
        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1
        return "\n".join(baris)

    def _gen_pikan_c(self, node) -> str:
        """Tarjamahkeun pikan gaya-C (init; kaayaan; langkah) jadi while Python,
        sabab Python teu boga struktur for 3-bagian sapertos C."""
        baris = []

        # Inisialisasi dijalankeun sakali saméméh loop
        if node.inisialisasi:
            baris.append(self._gen_stmt(node.inisialisasi))

        kaayaan = self._gen_eksp(node.kaayaan)
        baris.append(f"{self._inden()}while {kaayaan}:")

        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")

        # Langkah dijalankeun di tungtung unggal iterasi
        if node.langkah:
            baris.append(self._gen_stmt(node.langkah))
        self.level_inden -= 1

        return "\n".join(baris)

    def _gen_balikan(self, node: StatementBalikan) -> str:
        if node.nilai:
            return f"{self._inden()}return {self._gen_eksp(node.nilai)}"
        return f"{self._inden()}return"

    def _gen_cetak(self, node: StatementCetak) -> str:
        eksp_strs = ", ".join(self._gen_eksp(e) for e in node.ekspresi)
        return f"{self._inden()}print({eksp_strs})"

    def _gen_eksp(self, node: SimpulAST) -> str:
        if isinstance(node, LiteralNomer):
            return str(node.nilai)

        if isinstance(node, LiteralTulisan):
            return node.nilai  # Tulisan geus boga quote

        if isinstance(node, LiteralBool):
            return "True" if node.nilai else "False"

        if isinstance(node, LiteralKosong):
            return "None"

        if isinstance(node, Pananda):
            return node.ngaran

        if isinstance(node, EkspresiDua):
            kénca = self._gen_eksp(node.kénca)
            katuhu = self._gen_eksp(node.katuhu)

            # Map operator Sunda → Python
            op_map = {
                'jeung': 'and',
                'atawa': 'or',
                '==': '==',
                '!=': '!=',
                '<': '<',
                '>': '>',
                '<=': '<=',
                '>=': '>=',
                '+': '+',
                '-': '-',
                '*': '*',
                '/': '/',
                '%': '%',
                '**': '**',
            }
            op_py = op_map.get(node.operator, node.operator)
            return f"({kénca} {op_py} {katuhu})"

        if isinstance(node, EkspresiSahiji):
            operan = self._gen_eksp(node.operan)
            op_map = {
                '-': '-',
                '+': '+',
                'lain': 'not ',
            }
            op_py = op_map.get(node.operator, node.operator)
            return f"({op_py}{operan})"

        if isinstance(node, PanggilFungsi):
            args = ", ".join(self._gen_eksp(a) for a in node.argumen)
            # Petakeun ngaran fungsi bawaan basa Sunda kana fungsi Python aslina
            peta_fungsi_bawaan = {
                'panjang': 'len',
                'jenis': 'type',
                'wengku': 'range',
                'leuwih_loba': 'max',
                'leuwih_saeutik': 'min',
                'jumlahna': 'sum',
                'runtuyan': 'sorted',
            }
            ngaran_py = peta_fungsi_bawaan.get(node.ngaran, node.ngaran)
            return f"{ngaran_py}({args})"

        if isinstance(node, EkspresiDaptar):
            els = ", ".join(self._gen_eksp(e) for e in node.elemen)
            return f"[{els}]"

        if isinstance(node, AksesIndeks):
            obj = self._gen_eksp(node.objek)
            idx = self._gen_eksp(node.indeks)
            return f"{obj}[{idx}]"

        if isinstance(node, StatementCetak):
            return self._gen_cetak(node)

        return f"# [EKSPRESI TEU DIKENAL: {type(node).__name__}]"

    def tampilkeun_kode(self):
        print("\n" + "="*60)
        print("  HASIL GENERASI KODE PYTHON")
        print("="*60)
        kode = self.generate()
        for i, baris in enumerate(kode.split('\n'), 1):
            print(f"  {i:3} | {baris}")
        print("="*60)
        return kode

    def aya_kasalahan(self) -> bool:
        return len(self.kasalahan) > 0
