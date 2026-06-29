"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: AST NODES (Abstract Syntax Tree)
  Ngawangun struktur tangkal sintaksis abstrak
=============================================================
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any


# ─── BASE NODE ───────────────────────────────────────────────
class SimpulAST:
    """Kelas indung pikeun sadaya simpul AST"""
    def tampilkeun(self, inden=0) -> str:
        raise NotImplementedError


# ─── PROGRAM ─────────────────────────────────────────────────
@dataclass
class Program(SimpulAST):
    awakna: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        baris = [f"{sp}Program:"]
        for stmt in self.awakna:
            baris.append(stmt.tampilkeun(inden + 2))
        return "\n".join(baris)


# ─── LITERALS ────────────────────────────────────────────────
@dataclass
class LiteralNomer(SimpulAST):
    nilai: int | float

    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}LiteralNomer({self.nilai})"


@dataclass
class LiteralTulisan(SimpulAST):
    nilai: str

    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}LiteralTulisan({self.nilai!r})"


@dataclass
class LiteralBool(SimpulAST):
    nilai: bool

    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}LiteralBool({'bener' if self.nilai else 'salah'})"


@dataclass
class LiteralKosong(SimpulAST):
    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}LiteralKosong"


# ─── IDENTIFIER ──────────────────────────────────────────────
@dataclass
class Pananda(SimpulAST):
    ngaran: str

    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}Pananda({self.ngaran})"


# ─── EXPRESSIONS ─────────────────────────────────────────────
@dataclass
class EkspresiDua(SimpulAST):
    """Ekspresi dua sisi: kénca operator katuhu"""
    kénca: SimpulAST
    operator: str
    katuhu: SimpulAST

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiDua({self.operator}):"]
        lines.append(f"{sp}  kénca:")
        lines.append(self.kénca.tampilkeun(inden + 4))
        lines.append(f"{sp}  katuhu:")
        lines.append(self.katuhu.tampilkeun(inden + 4))
        return "\n".join(lines)


@dataclass
class EkspresiSahiji(SimpulAST):
    """Ekspresi sahiji sisi: operator operan"""
    operator: str
    operan: SimpulAST

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiSahiji({self.operator}):"]
        lines.append(self.operan.tampilkeun(inden + 2))
        return "\n".join(lines)


@dataclass
class PanggilFungsi(SimpulAST):
    ngaran: str
    argumen: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}PanggilFungsi({self.ngaran}):"]
        for arg in self.argumen:
            lines.append(arg.tampilkeun(inden + 2))
        return "\n".join(lines)


@dataclass
class AksesIndeks(SimpulAST):
    objek: SimpulAST
    indeks: SimpulAST

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}AksesIndeks:"]
        lines.append(f"{sp}  objek:")
        lines.append(self.objek.tampilkeun(inden + 4))
        lines.append(f"{sp}  indeks:")
        lines.append(self.indeks.tampilkeun(inden + 4))
        return "\n".join(lines)


@dataclass
class EkspresiDaptar(SimpulAST):
    elemen: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiDaptar:"]
        for el in self.elemen:
            lines.append(el.tampilkeun(inden + 2))
        return "\n".join(lines)


# ─── STATEMENTS ──────────────────────────────────────────────
@dataclass
class StatementEusian(SimpulAST):
    ngaran: str
    nilai: SimpulAST
    tipe_data: Optional[str] = None

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        tipe_str = f" [{self.tipe_data}]" if self.tipe_data else ""
        lines = [f"{sp}StatementEusian({self.ngaran}{tipe_str}):"]
        lines.append(self.nilai.tampilkeun(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementPami(SimpulAST):
    kaayaan: SimpulAST
    awak_leres: List[SimpulAST] = field(default_factory=list)
    tapi_pami: List[tuple] = field(default_factory=list)  # [(kaayaan, awak)]
    awak_silihna: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementPami:"]
        lines.append(f"{sp}  kaayaan:")
        lines.append(self.kaayaan.tampilkeun(inden + 4))
        lines.append(f"{sp}  leres:")
        for s in self.awak_leres:
            lines.append(s.tampilkeun(inden + 4))
        for cond, body in self.tapi_pami:
            lines.append(f"{sp}  tapi_pami:")
            lines.append(cond.tampilkeun(inden + 4))
            for s in body:
                lines.append(s.tampilkeun(inden + 4))
        if self.awak_silihna:
            lines.append(f"{sp}  silihna:")
            for s in self.awak_silihna:
                lines.append(s.tampilkeun(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementSalila(SimpulAST):
    kaayaan: SimpulAST
    awak: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementSalila:"]
        lines.append(f"{sp}  kaayaan:")
        lines.append(self.kaayaan.tampilkeun(inden + 4))
        lines.append(f"{sp}  awak:")
        for s in self.awak:
            lines.append(s.tampilkeun(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementPikan(SimpulAST):
    pananda: str
    iterabel: SimpulAST
    awak: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementPikan({self.pananda}):"]
        lines.append(f"{sp}  iterabel:")
        lines.append(self.iterabel.tampilkeun(inden + 4))
        lines.append(f"{sp}  awak:")
        for s in self.awak:
            lines.append(s.tampilkeun(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementPikanC(SimpulAST):
    """Gaya C: pikan (inisialisasi; kaayaan; langkah) { ... }"""
    inisialisasi: Optional[SimpulAST]
    kaayaan: SimpulAST
    langkah: Optional[SimpulAST]
    awak: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementPikanC:"]
        if self.inisialisasi:
            lines.append(f"{sp}  inisialisasi:")
            lines.append(self.inisialisasi.tampilkeun(inden + 4))
        lines.append(f"{sp}  kaayaan:")
        lines.append(self.kaayaan.tampilkeun(inden + 4))
        if self.langkah:
            lines.append(f"{sp}  langkah:")
            lines.append(self.langkah.tampilkeun(inden + 4))
        lines.append(f"{sp}  awak:")
        for s in self.awak:
            lines.append(s.tampilkeun(inden + 4))
        return "\n".join(lines)


@dataclass
class DeklarasiFungsi(SimpulAST):
    ngaran: str
    parameter: List[str] = field(default_factory=list)
    awak: List[SimpulAST] = field(default_factory=list)
    tipe_balikan: Optional[str] = None

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        params = ", ".join(self.parameter)
        lines = [f"{sp}DeklarasiFungsi({self.ngaran})[{params}]:"]
        for s in self.awak:
            lines.append(s.tampilkeun(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementBalikan(SimpulAST):
    nilai: Optional[SimpulAST] = None

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementBalikan:"]
        if self.nilai:
            lines.append(self.nilai.tampilkeun(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementCetak(SimpulAST):
    ekspresi: List[SimpulAST] = field(default_factory=list)

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementCetak:"]
        for e in self.ekspresi:
            lines.append(e.tampilkeun(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementEureun(SimpulAST):
    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}StatementEureun"


@dataclass
class StatementTeraskeun(SimpulAST):
    def tampilkeun(self, inden=0) -> str:
        return f"{' '*inden}StatementTeraskeun"


@dataclass
class StatementEkspresi(SimpulAST):
    ekspresi: SimpulAST

    def tampilkeun(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementEkspresi:"]
        lines.append(self.ekspresi.tampilkeun(inden + 2))
        return "\n".join(lines)
