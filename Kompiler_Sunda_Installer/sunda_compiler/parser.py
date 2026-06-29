"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: PARSER (Analisis Sintaksis)
  Ngubah token jadi AST (Abstract Syntax Tree)
=============================================================
"""

from typing import List, Optional
from .lexer import Token
from .ast_nodes import *


class KasalahanParser(Exception):
    def __init__(self, pesen: str, baris: int = 0, kolom: int = 0):
        super().__init__(pesen)
        self.baris = baris
        self.kolom = kolom


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = [t for t in tokens if t.tipe != 'EOF']
        self.tokens.append(Token('EOF', '', 0, 0))
        self.pos = 0
        self.kasalahan: List[str] = []

    # ─── HELPERS ────────────────────────────────────────────
    def token_ayeuna(self) -> Token:
        return self.tokens[self.pos]

    def token_salajengna(self) -> Token:
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return Token('EOF', '', 0, 0)

    def maju(self) -> Token:
        tok = self.token_ayeuna()
        self.pos += 1
        return tok

    def cocog(self, *tipe_token: str) -> bool:
        return self.token_ayeuna().tipe in tipe_token

    def harepkeun(self, tipe: str) -> Token:
        tok = self.token_ayeuna()
        if tok.tipe != tipe:
            raise KasalahanParser(
                f"Diharepkeun '{tipe}', tapi meunang '{tok.tipe}' ('{tok.nilai}')",
                tok.baris, tok.kolom
            )
        return self.maju()

    def sesa(self) -> bool:
        return not self.cocog('EOF')

    # ─── MAIN PARSE ─────────────────────────────────────────
    def parse(self) -> Program:
        """Entry point — ngahasilkeun program"""
        program = Program()
        while self.sesa():
            pos_saméméh = self.pos
            try:
                stmt = self.parse_statement()
                if stmt:
                    program.awakna.append(stmt)
                # Titik koma opsional
                while self.cocog('TITIK_KOMA'):
                    self.maju()
            except KasalahanParser as e:
                self.kasalahan.append(
                    f"Kasalahan dina baris {e.baris}, kolom {e.kolom}: {e}"
                )
                # Panik recovery: maju nepi titik koma atawa tutup blok
                while self.sesa() and not self.cocog('TITIK_KOMA', 'KURUNG_KURAWAL_TUTUP'):
                    self.maju()
                if self.cocog('TITIK_KOMA'):
                    self.maju()

            # Pengaman: lamun posisi token teu maju sama sakali
            # (statement gagal tapi teu aya nu bisa di-skip), paksa maju
            # sangkan parser teu hang tanpa wates (infinite loop).
            if self.pos == pos_saméméh:
                if self.sesa():
                    tok = self.token_ayeuna()
                    self.kasalahan.append(
                        f"Kasalahan dina baris {tok.baris}, kolom {tok.kolom}: "
                        f"teu bisa parse token '{tok.nilai}' (tipe: {tok.tipe})"
                    )
                self.maju()
        return program

    # ─── STATEMENTS ─────────────────────────────────────────
    def parse_statement(self) -> Optional[SimpulAST]:
        tok = self.token_ayeuna()

        if tok.tipe == 'NYIEUN_FUNGSI':
            return self.parse_fungsi()
        elif tok.tipe == 'PAMI':
            return self.parse_pami()
        elif tok.tipe == 'SALILA':
            return self.parse_salila()
        elif tok.tipe == 'PIKAN':
            return self.parse_pikan()
        elif tok.tipe == 'BALIKAN':
            return self.parse_balikan()
        elif tok.tipe == 'EUREUN':
            self.maju()
            return StatementEureun()
        elif tok.tipe == 'TERASKEUN':
            self.maju()
            return StatementTeraskeun()
        elif tok.tipe in ('CETAK', 'TAMPILKEUN'):
            return self.parse_cetak()
        elif tok.tipe in ('DATATYPE_INT', 'DATATYPE_STR', 'DATATYPE_FLOAT',
                          'DATATYPE_BOOL', 'DAPTAR'):
            return self.parse_deklarasi_tipe()
        else:
            return self.parse_statement_ekspresi()

    def parse_blok(self) -> List[SimpulAST]:
        """Parse blok kode dina kurung kurawal"""
        self.harepkeun('KURUNG_KURAWAL_BUKA')
        stmts = []
        while self.sesa() and not self.cocog('KURUNG_KURAWAL_TUTUP'):
            pos_saméméh = self.pos
            try:
                stmt = self.parse_statement()
                if stmt:
                    stmts.append(stmt)
                while self.cocog('TITIK_KOMA'):
                    self.maju()
            except KasalahanParser as e:
                self.kasalahan.append(
                    f"Kasalahan dina baris {e.baris}, kolom {e.kolom}: {e}"
                )
                while self.sesa() and not self.cocog('TITIK_KOMA', 'KURUNG_KURAWAL_TUTUP'):
                    self.maju()
                if self.cocog('TITIK_KOMA'):
                    self.maju()

            # Pengaman infinite-loop sarua jeung di parse() utama
            if self.pos == pos_saméméh:
                if self.sesa() and not self.cocog('KURUNG_KURAWAL_TUTUP'):
                    tok = self.token_ayeuna()
                    self.kasalahan.append(
                        f"Kasalahan dina baris {tok.baris}, kolom {tok.kolom}: "
                        f"teu bisa parse token '{tok.nilai}' (tipe: {tok.tipe})"
                    )
                    self.maju()
                else:
                    break
        self.harepkeun('KURUNG_KURAWAL_TUTUP')
        return stmts

    def parse_fungsi(self) -> DeklarasiFungsi:
        """nyieun namaFungsi(param1, param2) { ... } -- parameter bisa polos
        (param1) atawa bertipe (angka param1, tulisan param2)"""
        self.harepkeun('NYIEUN_FUNGSI')
        ngaran = self.harepkeun('PANANDA').nilai
        self.harepkeun('KURUNG_BUKA')

        parameter = []
        while not self.cocog('KURUNG_TUTUP', 'EOF'):
            # Parameter bisa didahuluan ku tipe data (angka/tulisan/desimal/bool/daptar)
            if self.cocog('DATATYPE_INT', 'DATATYPE_STR', 'DATATYPE_FLOAT',
                          'DATATYPE_BOOL', 'DAPTAR'):
                self.maju()  # skip tipe data, parser ieu teu nyimpen tipe parameter
            param = self.harepkeun('PANANDA').nilai
            parameter.append(param)
            if self.cocog('KOMA'):
                self.maju()

        self.harepkeun('KURUNG_TUTUP')
        awak = self.parse_blok()
        return DeklarasiFungsi(ngaran=ngaran, parameter=parameter, awak=awak)

    def parse_pami(self) -> StatementPami:
        """pami (kaayaan) { ... } tapi_pami (kaayaan) { ... } silihna { ... }"""
        self.harepkeun('PAMI')
        self.harepkeun('KURUNG_BUKA')
        kaayaan = self.parse_ekspresi()
        self.harepkeun('KURUNG_TUTUP')
        awak_leres = self.parse_blok()

        tapi_pami = []
        while self.cocog('TAPI_PAMI'):
            self.maju()
            self.harepkeun('KURUNG_BUKA')
            cond = self.parse_ekspresi()
            self.harepkeun('KURUNG_TUTUP')
            body = self.parse_blok()
            tapi_pami.append((cond, body))

        awak_silihna = []
        if self.cocog('SILIHNA'):
            self.maju()
            awak_silihna = self.parse_blok()

        return StatementPami(
            kaayaan=kaayaan,
            awak_leres=awak_leres,
            tapi_pami=tapi_pami,
            awak_silihna=awak_silihna
        )

    def parse_salila(self) -> StatementSalila:
        """salila (kaayaan) { ... }"""
        self.harepkeun('SALILA')
        self.harepkeun('KURUNG_BUKA')
        kaayaan = self.parse_ekspresi()
        self.harepkeun('KURUNG_TUTUP')
        awak = self.parse_blok()
        return StatementSalila(kaayaan=kaayaan, awak=awak)

    def parse_pikan(self) -> SimpulAST:
        """Dua gaya didukung:
        1) For-each: pikan (pananda dina ekspresi) { ... }
        2) Gaya C : pikan (inisialisasi; kaayaan; langkah) { ... }
        Parser ngabédakeun ku ngintip aya/euweuh TITIK_KOMA saméméh KURUNG_TUTUP."""
        self.harepkeun('PIKAN')
        self.harepkeun('KURUNG_BUKA')

        # Ngintip: lamun token salajengna (saatos pananda) nyaéta EUSIAN
        # tuluy aya TITIK_KOMA di hareup, ieu gaya C.
        if self._cek_gaya_c():
            return self._parse_pikan_gaya_c()
        else:
            return self._parse_pikan_foreach()

    def _cek_gaya_c(self) -> bool:
        """Tingali heula kadalemna lebet kurung pikeun manggihan TITIK_KOMA
        saméméh KURUNG_TUTUP nu cocog (tanpa ngarobah posisi parser)."""
        pos_simpen = self.pos
        kadalem = 1
        while self.sesa():
            tok = self.token_ayeuna()
            if tok.tipe == 'KURUNG_BUKA':
                kadalem += 1
            elif tok.tipe == 'KURUNG_TUTUP':
                kadalem -= 1
                if kadalem == 0:
                    break
            elif tok.tipe == 'TITIK_KOMA' and kadalem == 1:
                self.pos = pos_simpen
                return True
            self.maju()
        self.pos = pos_simpen
        return False

    def _parse_pikan_foreach(self) -> StatementPikan:
        """pikan (pananda dina ekspresi) { ... }"""
        pananda = self.harepkeun('PANANDA').nilai
        nxt = self.token_ayeuna()
        if nxt.tipe == 'PANANDA' and nxt.nilai == 'dina':
            self.maju()
        iterabel = self.parse_ekspresi()
        self.harepkeun('KURUNG_TUTUP')
        awak = self.parse_blok()
        return StatementPikan(pananda=pananda, iterabel=iterabel, awak=awak)

    def _parse_pikan_gaya_c(self) -> StatementPikanC:
        """pikan (inisialisasi; kaayaan; langkah) { ... }
        Conto: pikan (i = 1; i <= 5; i = i + 1) { ... }"""
        # Inisialisasi (statement assignment atawa deklarasi tipe)
        inisialisasi = None
        if not self.cocog('TITIK_KOMA'):
            inisialisasi = self.parse_statement_ekspresi_atawa_deklarasi()
        self.harepkeun('TITIK_KOMA')

        # Kaayaan (ekspresi boolean)
        kaayaan = self.parse_ekspresi()
        self.harepkeun('TITIK_KOMA')

        # Langkah (statement assignment, dijalankeun unggal iterasi)
        langkah = None
        if not self.cocog('KURUNG_TUTUP'):
            langkah = self.parse_statement_ekspresi_atawa_deklarasi()
        self.harepkeun('KURUNG_TUTUP')

        awak = self.parse_blok()
        return StatementPikanC(
            inisialisasi=inisialisasi, kaayaan=kaayaan,
            langkah=langkah, awak=awak
        )

    def parse_statement_ekspresi_atawa_deklarasi(self) -> SimpulAST:
        """Pikeun dipaké di jero parentheses pikan-gaya-C, dimana
        teu aya titik koma di tungtung statement (titik koma dipaké
        salaku separator antara inisialisasi/kaayaan/langkah)."""
        if self.cocog('DATATYPE_INT', 'DATATYPE_STR', 'DATATYPE_FLOAT',
                      'DATATYPE_BOOL', 'DAPTAR'):
            return self.parse_deklarasi_tipe()
        return self.parse_statement_ekspresi()

    def parse_balikan(self) -> StatementBalikan:
        """balikan [ekspresi]"""
        self.harepkeun('BALIKAN')
        if self.cocog('TITIK_KOMA', 'KURUNG_KURAWAL_TUTUP', 'EOF'):
            return StatementBalikan(nilai=None)
        nilai = self.parse_ekspresi()
        return StatementBalikan(nilai=nilai)

    def parse_cetak(self) -> StatementCetak:
        """Dua gaya didukung:
        1) Jeung kurung: cetak(ekspresi, ekspresi2, ...)
        2) Tanpa kurung: cetak ekspresi, ekspresi2, ..."""
        self.maju()  # consume 'cetak' / 'tampilkeun' / 'print'
        ekspresis = []

        if self.cocog('KURUNG_BUKA'):
            self.maju()
            while not self.cocog('KURUNG_TUTUP', 'EOF'):
                ekspresis.append(self.parse_ekspresi())
                if self.cocog('KOMA'):
                    self.maju()
            self.harepkeun('KURUNG_TUTUP')
        else:
            # Gaya tanpa kurung: cetak ekspresi[, ekspresi...] nepi titik koma/EOL
            if not self.cocog('TITIK_KOMA', 'KURUNG_KURAWAL_TUTUP', 'EOF'):
                ekspresis.append(self.parse_ekspresi())
                while self.cocog('KOMA'):
                    self.maju()
                    ekspresis.append(self.parse_ekspresi())

        return StatementCetak(ekspresi=ekspresis)

    def parse_deklarasi_tipe(self) -> StatementEusian:
        """angka x = 10; tulisan ngaran = "Andi";"""
        tipe_data = self.maju().tipe  # angka / tulisan / desimal / bool
        ngaran = self.harepkeun('PANANDA').nilai
        self.harepkeun('EUSIAN')
        nilai = self.parse_ekspresi()
        return StatementEusian(ngaran=ngaran, nilai=nilai, tipe_data=tipe_data)

    def parse_statement_ekspresi(self) -> Optional[SimpulAST]:
        """ekspresi atawa assignment"""
        eksp = self.parse_ekspresi()

        # Cek assignment biasa: x = ...
        if self.cocog('EUSIAN') and isinstance(eksp, Pananda):
            self.maju()
            nilai = self.parse_ekspresi()
            return StatementEusian(ngaran=eksp.ngaran, nilai=nilai)

        # Cek compound assignment: x += ... / x -= ... / x *= ... / x /= ...
        peta_compound = {
            'TAMBAH_EUSIAN': '+',
            'KURANG_EUSIAN': '-',
            'KALI_EUSIAN': '*',
            'BAGI_EUSIAN': '/',
        }
        if self.token_ayeuna().tipe in peta_compound and isinstance(eksp, Pananda):
            op = peta_compound[self.maju().tipe]
            nilai = self.parse_ekspresi()
            # Desugar: x OP= y  →  x = x OP y
            nilai_anyar = EkspresiDua(kénca=Pananda(ngaran=eksp.ngaran), operator=op, katuhu=nilai)
            return StatementEusian(ngaran=eksp.ngaran, nilai=nilai_anyar)

        return StatementEkspresi(ekspresi=eksp)

    # ─── EXPRESSIONS ────────────────────────────────────────
    def parse_ekspresi(self) -> SimpulAST:
        return self.parse_atawa()

    def parse_atawa(self) -> SimpulAST:
        kénca = self.parse_jeung()
        while self.cocog('ATAWA'):
            op = self.maju().nilai
            katuhu = self.parse_jeung()
            kénca = EkspresiDua(kénca=kénca, operator=op, katuhu=katuhu)
        return kénca

    def parse_jeung(self) -> SimpulAST:
        kénca = self.parse_teu_sarua()
        while self.cocog('JEUNG'):
            op = self.maju().nilai
            katuhu = self.parse_teu_sarua()
            kénca = EkspresiDua(kénca=kénca, operator=op, katuhu=katuhu)
        return kénca

    def parse_teu_sarua(self) -> SimpulAST:
        if self.cocog('LAIN'):
            op = self.maju().nilai
            operan = self.parse_bandingan()
            return EkspresiSahiji(operator='lain', operan=operan)
        return self.parse_bandingan()

    def parse_bandingan(self) -> SimpulAST:
        kénca = self.parse_tambah_kurang()
        while self.cocog('SAMI_SARENG', 'BENTEN_SARENG', 'ALIT_SAMI',
                          'AGEN_SAMI', 'LANGKUNG_ALIT', 'LANGKUNG_AGEN'):
            op = self.maju().nilai
            katuhu = self.parse_tambah_kurang()
            kénca = EkspresiDua(kénca=kénca, operator=op, katuhu=katuhu)
        return kénca

    def parse_tambah_kurang(self) -> SimpulAST:
        kénca = self.parse_kali_bagi()
        while self.cocog('TAMBAH', 'KURANG'):
            op = self.maju().nilai
            katuhu = self.parse_kali_bagi()
            kénca = EkspresiDua(kénca=kénca, operator=op, katuhu=katuhu)
        return kénca

    def parse_kali_bagi(self) -> SimpulAST:
        kénca = self.parse_sahiji()
        while self.cocog('KALI', 'BAGI', 'SISA_BAGI', 'PANGKAT'):
            op = self.maju().nilai
            katuhu = self.parse_sahiji()
            kénca = EkspresiDua(kénca=kénca, operator=op, katuhu=katuhu)
        return kénca

    def parse_sahiji(self) -> SimpulAST:
        tok = self.token_ayeuna()

        if self.cocog('KURANG', 'TAMBAH'):
            op = self.maju().nilai
            operan = self.parse_utama()
            return EkspresiSahiji(operator=op, operan=operan)

        return self.parse_utama()

    def parse_utama(self) -> SimpulAST:
        tok = self.token_ayeuna()

        # Literal angka
        if tok.tipe == 'NOMER':
            self.maju()
            return LiteralNomer(int(tok.nilai))

        if tok.tipe == 'DESIMAL':
            self.maju()
            return LiteralNomer(float(tok.nilai))

        # Literal tulisan
        if tok.tipe in ('TULISAN_GANDA', 'TULISAN_TUNGGAL', 'TULISAN_LOBA',
                         'FSTRING_GANDA', 'FSTRING_TUNGGAL',
                         'RAW_STRING_GANDA', 'RAW_STRING_TUNGGAL'):
            self.maju()
            return LiteralTulisan(tok.nilai)

        # Boolean
        if tok.tipe == 'BENER':
            self.maju()
            return LiteralBool(True)
        if tok.tipe == 'SALAH':
            self.maju()
            return LiteralBool(False)

        # Kosong (None)
        if tok.tipe == 'KOSONG':
            self.maju()
            return LiteralKosong()

        # Pananda / function call
        if tok.tipe == 'PANANDA':
            self.maju()
            # Function call
            if self.cocog('KURUNG_BUKA'):
                self.maju()
                argumen = []
                while not self.cocog('KURUNG_TUTUP', 'EOF'):
                    argumen.append(self.parse_ekspresi())
                    if self.cocog('KOMA'):
                        self.maju()
                self.harepkeun('KURUNG_TUTUP')
                node = PanggilFungsi(ngaran=tok.nilai, argumen=argumen)
            else:
                node = Pananda(ngaran=tok.nilai)

            # Akses indeks
            while self.cocog('KURUNG_SIKU_BUKA'):
                self.maju()
                indeks = self.parse_ekspresi()
                self.harepkeun('KURUNG_SIKU_TUTUP')
                node = AksesIndeks(objek=node, indeks=indeks)

            return node

        # Daptar
        if tok.tipe == 'KURUNG_SIKU_BUKA':
            return self.parse_daptar()

        # Ekspresi dikurung
        if tok.tipe == 'KURUNG_BUKA':
            self.maju()
            eksp = self.parse_ekspresi()
            self.harepkeun('KURUNG_TUTUP')
            return eksp

        # cetak/tampilkeun bisa juga jadi ekspresi
        if tok.tipe in ('CETAK', 'TAMPILKEUN'):
            return self.parse_cetak()

        raise KasalahanParser(
            f"Token teu dikenal: '{tok.nilai}' (tipe: {tok.tipe})",
            tok.baris, tok.kolom
        )

    def parse_daptar(self) -> EkspresiDaptar:
        """[a, b, c]"""
        self.harepkeun('KURUNG_SIKU_BUKA')
        elemen = []
        while not self.cocog('KURUNG_SIKU_TUTUP', 'EOF'):
            elemen.append(self.parse_ekspresi())
            if self.cocog('KOMA'):
                self.maju()
        self.harepkeun('KURUNG_SIKU_TUTUP')
        return EkspresiDaptar(elemen=elemen)

    # ─── ERROR HANDLING ─────────────────────────────────────
    def aya_kasalahan(self) -> bool:
        return len(self.kasalahan) > 0

    def tampilkeun_kasalahan(self):
        print("\n[KASALAHAN PARSER]")
        for err in self.kasalahan:
            print(f"  ✗ {err}")
