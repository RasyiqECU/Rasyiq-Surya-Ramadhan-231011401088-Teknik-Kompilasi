"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: CODE OPTIMIZATION (Optimasi Kode)
  Optimasi AST saméméh code generation:
  - Constant Folding: 2 + 3 → 5
  - Dead Code Elimination
  - Constant Propagation
=============================================================
"""

from typing import List, Dict, Any, Optional
from .ast_nodes import *


class Optimizer:
    def __init__(self, ast: Program):
        self.ast = ast
        self.catetan: List[str] = []
        self.itungan_optimasi = 0

    def optimasi(self) -> Program:
        """Jalankeun sadaya optimasi"""
        print("\n" + "="*60)
        print("  OPTIMASI KODE")
        print("="*60)
        program_anyar = Program()
        for stmt in self.ast.awakna:
            opt_stmt = self._opt_stmt(stmt)
            if opt_stmt is not None:
                program_anyar.awakna.append(opt_stmt)

        print(f"  Total optimasi: {self.itungan_optimasi} transformasi")
        if self.catetan:
            print("\n  Catetan Optimasi:")
            for c in self.catetan:
                print(f"  ✓ {c}")
        else:
            print("  (teu aya optimasi nu diterapkeun)")
        print("="*60)
        return program_anyar

    def _opt_stmt(self, node: SimpulAST) -> Optional[SimpulAST]:
        if isinstance(node, StatementEusian):
            return StatementEusian(
                ngaran=node.ngaran,
                nilai=self._opt_eksp(node.nilai),
                tipe_data=node.tipe_data
            )

        if isinstance(node, DeklarasiFungsi):
            awak_baru = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return DeklarasiFungsi(
                ngaran=node.ngaran,
                parameter=node.parameter,
                awak=awak_baru,
                tipe_balikan=node.tipe_balikan
            )

        if isinstance(node, StatementPami):
            kaayaan_opt = self._opt_eksp(node.kaayaan)
            # Dead code elimination: pami (bener) selalu dijalankeun
            if isinstance(kaayaan_opt, LiteralBool):
                if kaayaan_opt.nilai:
                    self._catat("Dead code elimination: blok 'silihna' dihapus (kaayaan salawasna bener)")
                    awak_baru = [s for s in (self._opt_stmt(s) for s in node.awak_leres) if s is not None]
                    return Program(awakna=awak_baru)  # Inline blok
                else:
                    self._catat("Dead code elimination: blok 'pami' dihapus (kaayaan salawasna salah)")
                    if node.awak_silihna:
                        awak_baru = [s for s in (self._opt_stmt(s) for s in node.awak_silihna) if s is not None]
                        return Program(awakna=awak_baru)
                    return None

            awak_leres_opt = [s for s in (self._opt_stmt(s) for s in node.awak_leres) if s is not None]
            tapi_pami_opt = []
            for cond, body in node.tapi_pami:
                body_opt = [s for s in (self._opt_stmt(s) for s in body) if s is not None]
                tapi_pami_opt.append((self._opt_eksp(cond), body_opt))
            silihna_opt = [s for s in (self._opt_stmt(s) for s in node.awak_silihna) if s is not None]

            return StatementPami(
                kaayaan=kaayaan_opt,
                awak_leres=awak_leres_opt,
                tapi_pami=tapi_pami_opt,
                awak_silihna=silihna_opt
            )

        if isinstance(node, StatementSalila):
            kaayaan_opt = self._opt_eksp(node.kaayaan)
            # Dead code: salila (salah) → hapus
            if isinstance(kaayaan_opt, LiteralBool) and not kaayaan_opt.nilai:
                self._catat("Dead code elimination: loop 'salila' dihapus (kaayaan salawasna salah)")
                return None
            awak_opt = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return StatementSalila(kaayaan=kaayaan_opt, awak=awak_opt)

        if isinstance(node, StatementPikan):
            iter_opt = self._opt_eksp(node.iterabel)
            awak_opt = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return StatementPikan(pananda=node.pananda, iterabel=iter_opt, awak=awak_opt)

        if isinstance(node, StatementPikanC):
            inisialisasi_opt = self._opt_stmt(node.inisialisasi) if node.inisialisasi else None
            kaayaan_opt = self._opt_eksp(node.kaayaan)
            langkah_opt = self._opt_stmt(node.langkah) if node.langkah else None
            awak_opt = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return StatementPikanC(
                inisialisasi=inisialisasi_opt, kaayaan=kaayaan_opt,
                langkah=langkah_opt, awak=awak_opt
            )

        if isinstance(node, StatementBalikan):
            nilai_opt = self._opt_eksp(node.nilai) if node.nilai else None
            return StatementBalikan(nilai=nilai_opt)

        if isinstance(node, StatementCetak):
            eksp_opt = [self._opt_eksp(e) for e in node.ekspresi]
            return StatementCetak(ekspresi=eksp_opt)

        if isinstance(node, StatementEkspresi):
            return StatementEkspresi(ekspresi=self._opt_eksp(node.ekspresi))

        return node

    def _opt_eksp(self, node: SimpulAST) -> SimpulAST:
        if not isinstance(node, EkspresiDua):
            if isinstance(node, EkspresiSahiji):
                operan_opt = self._opt_eksp(node.operan)
                # Constant folding untuk unary
                if node.operator == '-' and isinstance(operan_opt, LiteralNomer):
                    self._catat(f"Constant folding: -{operan_opt.nilai} → {-operan_opt.nilai}")
                    return LiteralNomer(-operan_opt.nilai)
                if node.operator == 'lain' and isinstance(operan_opt, LiteralBool):
                    self._catat(f"Constant folding: lain {operan_opt.nilai} → {not operan_opt.nilai}")
                    return LiteralBool(not operan_opt.nilai)
                return EkspresiSahiji(operator=node.operator, operan=operan_opt)

            if isinstance(node, PanggilFungsi):
                argumen_opt = [self._opt_eksp(a) for a in node.argumen]
                return PanggilFungsi(ngaran=node.ngaran, argumen=argumen_opt)

            if isinstance(node, EkspresiDaptar):
                elemen_opt = [self._opt_eksp(e) for e in node.elemen]
                return EkspresiDaptar(elemen=elemen_opt)

            if isinstance(node, AksesIndeks):
                return AksesIndeks(
                    objek=self._opt_eksp(node.objek),
                    indeks=self._opt_eksp(node.indeks)
                )

            return node

        # ─ EkspresiDua ───────────────────────────────────────
        kénca = self._opt_eksp(node.kénca)
        katuhu = self._opt_eksp(node.katuhu)

        # Constant Folding — dua literal nomer
        if isinstance(kénca, LiteralNomer) and isinstance(katuhu, LiteralNomer):
            hasil = self._hitung(kénca.nilai, node.operator, katuhu.nilai)
            if hasil is not None:
                self._catat(
                    f"Constant folding: {kénca.nilai} {node.operator} {katuhu.nilai} → {hasil}"
                )
                if isinstance(hasil, bool):
                    return LiteralBool(hasil)
                return LiteralNomer(hasil)

        # Constant Folding — dua literal tulisan (concatenation)
        if (isinstance(kénca, LiteralTulisan) and isinstance(katuhu, LiteralTulisan)
                and node.operator == '+'):
            gabung = kénca.nilai[:-1] + katuhu.nilai[1:]  # Hapus quote luar
            self._catat(f"Constant folding: gabungan string")
            return LiteralTulisan(f'"{gabung}"')

        # Identity & Annihilation Laws
        if node.operator == '+':
            if isinstance(katuhu, LiteralNomer) and katuhu.nilai == 0:
                self._catat(f"Optimasi: X + 0 → X")
                return kénca
            if isinstance(kénca, LiteralNomer) and kénca.nilai == 0:
                self._catat(f"Optimasi: 0 + X → X")
                return katuhu

        if node.operator == '-':
            if isinstance(katuhu, LiteralNomer) and katuhu.nilai == 0:
                self._catat(f"Optimasi: X - 0 → X")
                return kénca

        if node.operator == '*':
            if isinstance(katuhu, LiteralNomer) and katuhu.nilai == 1:
                self._catat(f"Optimasi: X * 1 → X")
                return kénca
            if isinstance(kénca, LiteralNomer) and kénca.nilai == 1:
                self._catat(f"Optimasi: 1 * X → X")
                return katuhu
            if (isinstance(katuhu, LiteralNomer) and katuhu.nilai == 0 or
                    isinstance(kénca, LiteralNomer) and kénca.nilai == 0):
                self._catat(f"Optimasi: X * 0 → 0")
                return LiteralNomer(0)

        if node.operator == '/':
            if isinstance(katuhu, LiteralNomer) and katuhu.nilai == 1:
                self._catat(f"Optimasi: X / 1 → X")
                return kénca

        return EkspresiDua(kénca=kénca, operator=node.operator, katuhu=katuhu)

    def _hitung(self, kénca, op, katuhu):
        try:
            ops = {
                '+': lambda a, b: a + b,
                '-': lambda a, b: a - b,
                '*': lambda a, b: a * b,
                '/': lambda a, b: a / b if b != 0 else None,
                '%': lambda a, b: a % b,
                '**': lambda a, b: a ** b,
                '==': lambda a, b: a == b,
                '!=': lambda a, b: a != b,
                '<': lambda a, b: a < b,
                '>': lambda a, b: a > b,
                '<=': lambda a, b: a <= b,
                '>=': lambda a, b: a >= b,
            }
            if op in ops:
                return ops[op](kénca, katuhu)
        except Exception:
            pass
        return None

    def _catat(self, pesen: str):
        self.catetan.append(pesen)
        self.itungan_optimasi += 1
