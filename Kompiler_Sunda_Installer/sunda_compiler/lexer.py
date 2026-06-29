"""
=============================================================
  KOMPILER MINI BAHASA SUNDA
  Modul: LEXER (Analisis Leksikal)
  Ngubah kode sumber jadi token-token
=============================================================
"""

import re
from dataclasses import dataclass
from typing import List, Optional


# ─── TOKEN DEFINITION ────────────────────────────────────────
@dataclass
class Token:
    tipe: str
    nilai: str
    baris: int
    kolom: int

    def __repr__(self):
        return f"Token({self.tipe}, {self.nilai!r}, baris={self.baris}, kol={self.kolom})"


# ─── TOKEN SPEC ──────────────────────────────────────────────
token_spec = [
    ('KOMENTAR_LOBA',         r'/\*[\s\S]*?\*/'),
    ('KOMENTAR_SAJAJAR',      r'//[^\n]*'),
    ('FSTRING_GANDA',         r'f"([^"\\]|\\.)*"'),
    ('FSTRING_TUNGGAL',       r"f'([^'\\]|\\.)*'"),
    ('RAW_STRING_TUNGGAL',    r"r'[^']*'"),
    ('RAW_STRING_GANDA',      r'r"[^"]*"'),
    ('TULISAN_LOBA',          r'"""[\s\S]*?"""'),
    ('TULISAN_GANDA',         r'"([^"\\]|\\.)*"'),
    ('TULISAN_TUNGGAL',       r"'([^'\\]|\\.)*'"),
    ('DESIMAL',               r'\d+\.\d+'),
    ('NOMER',                 r'\d+'),

    # Keywords Bahasa Sunda (baku + sinonim dialek Wewengkon Kuningan-Cilimus)
    # Sumber sinonim: kosakata otentik dialek Kuningan/Cilimus, supados idéntitas
    # basa lokal leuwih karasa, lain ngan Sunda baku/Bandung wungkul.
    ('NYIEUN_FUNGSI',         r'\bnyieun\b'),
    ('BALIKAN',               r'\bbalikan\b'),
    ('PAMI',                  r'\bpami\b'),
    ('TAPI_PAMI',             r'\btapi_pami\b'),
    ('SILIHNA',               r'\bsilihna\b'),
    ('PIKAN',                 r'\bpikan\b'),
    ('SALILA',                r'\bsalila\b|\bsalilana\b'),       # 'salilana' = sapanjang waktu (has Kuningan)
    ('JEUNG',                 r'\bjeung\b'),
    ('ATAWA',                 r'\batawa\b'),
    ('LAIN',                  r'\blain\b'),
    ('EUREUN',                r'\beureun\b'),
    ('TERASKEUN',             r'\bteraskeun\b|\bterus_we\b'),     # 'terus wé' = lanjut bae (has Kuningan)
    ('CETAK',                 r'\bcetak\b|\bcaritakeun\b'),       # 'caritakeun' = caritakeun ka batur
    ('TAMPILKEUN',            r'\btampilkeun\b'),
    ('DATATYPE_INT',          r'\bangka\b'),
    ('DATATYPE_STR',          r'\btulisan\b'),
    ('DATATYPE_FLOAT',        r'\bdesimal\b'),
    ('DATATYPE_BOOL',         r'\bbenerteu\b'),
    ('BENER',                 r'\bbener\b'),
    ('SALAH',                 r'\bsalah\b'),
    ('KOSONG',                r'\bkosong\b'),
    ('DAPTAR',                r'\bdaptar\b'),

    # Modifier/idiom khas dialek Kuningan-Cilimus (sadia pikeun komentar/ekspresi)
    # 'nemen' = bener-bener, 'agéh' = gancang/enggal, 'nyeuleu' = ningali
    ('NEMEN',                 r'\bnemen\b'),
    ('AGEH',                  r'\bagéh\b|\bageh\b'),
    ('NYEULEU',               r'\bnyeuleu\b'),

    # Identifiers & Operators
    ('PANANDA',               r'[a-zA-Z_]\w*'),
    ('SAMI_SARENG',           r'=='),
    ('BENTEN_SARENG',         r'!='),
    ('ALIT_SAMI',             r'<='),
    ('AGEN_SAMI',             r'>='),
    ('LANGKUNG_ALIT',         r'<'),
    ('LANGKUNG_AGEN',         r'>'),
    ('EUSIAN',                r'='),
    ('PANGKAT',               r'\*\*'),
    ('TAMBAH_EUSIAN',         r'\+='),
    ('KURANG_EUSIAN',         r'-='),
    ('KALI_EUSIAN',           r'\*='),
    ('BAGI_EUSIAN',           r'/='),
    ('TAMBAH',                r'\+'),
    ('KURANG',                r'-'),
    ('KALI',                  r'\*'),
    ('BAGI',                  r'/'),
    ('SISA_BAGI',             r'%'),

    # Delimiters
    ('KURUNG_BUKA',           r'\('),
    ('KURUNG_TUTUP',          r'\)'),
    ('KURUNG_KURAWAL_BUKA',   r'\{'),
    ('KURUNG_KURAWAL_TUTUP',  r'\}'),
    ('KURUNG_SIKU_BUKA',      r'\['),
    ('KURUNG_SIKU_TUTUP',     r'\]'),
    ('TITIK_KOMA',            r';'),
    ('TITIK_DUA',             r':'),
    ('KOMA',                  r','),
    ('TITIK',                 r'\.'),
    ('SPASI',                 r'\s+'),
    ('TEU_KANYAHO',           r'.'),
]


# ─── LEXER CLASS ─────────────────────────────────────────────
class Lexer:
    def __init__(self, sumber: str):
        self.sumber = sumber
        self.tokens: List[Token] = []
        self.kasalahan: List[str] = []

    def tokenisasi(self) -> List[Token]:
        """Ngubah kode sumber jadi daptar token"""
        pola_gabung = '|'.join(f'(?P<{tipe}>{pola})' for tipe, pola in token_spec)
        regex = re.compile(pola_gabung, re.DOTALL)

        baris = 1
        awal_baris = 0

        for m in regex.finditer(self.sumber):
            tipe = m.lastgroup
            nilai = m.group()
            kolom = m.start() - awal_baris + 1

            # Hitung baris
            if tipe == 'SPASI':
                newlines = nilai.count('\n')
                if newlines:
                    baris += newlines
                    awal_baris = m.start() + nilai.rfind('\n') + 1
                continue  # Skip spasi

            if tipe == 'KOMENTAR_LOBA' or tipe == 'KOMENTAR_SAJAJAR':
                # Tetep hitung baris di komentar
                newlines = nilai.count('\n')
                if newlines:
                    baris += newlines
                    awal_baris = m.start() + nilai.rfind('\n') + 1
                continue  # Skip komentar

            if tipe == 'TEU_KANYAHO':
                err = f"Karakter teu kanyaho '{nilai}' dina baris {baris}, kolom {kolom}"
                self.kasalahan.append(err)
                continue

            tok = Token(tipe, nilai, baris, kolom)
            self.tokens.append(tok)

        # Tambah token EOF
        self.tokens.append(Token('EOF', '', baris, 0))
        return self.tokens

    def tampilkeun_tokens(self):
        """Nampilkeun sadaya token"""
        print("\n" + "="*60)
        print("  HASIL ANALISIS LEKSIKAL (LEXER)")
        print("="*60)
        print(f"{'NO':<4} {'TIPE':<25} {'NILAI':<20} {'BARIS':<6} {'KOLOM'}")
        print("-"*60)
        for i, tok in enumerate(self.tokens, 1):
            if tok.tipe != 'EOF':
                print(f"{i:<4} {tok.tipe:<25} {repr(tok.nilai):<20} {tok.baris:<6} {tok.kolom}")
        print("="*60)

    def aya_kasalahan(self) -> bool:
        return len(self.kasalahan) > 0

    def tampilkeun_kasalahan(self):
        print("\n[KASALAHAN LEXER]")
        for err in self.kasalahan:
            print(f"  ✗ {err}")
