# Kompiler Mini Bahasa Sunda
### Dokumentasi Tugas UAS — Kompilasi & Interpretasi Bahasa

---

## 1. Pendahuluan

Proyek ini ngawangun **kompiler mini** pikeun bahasa pamrograman lokal anu dingaranan **Bahasa Sunda Compiler**, ngagunakeun sintaksis jeung kosa kata Basa Sunda. Sadaya kode kompiler ditulis 100% dina **Python** (teu aya bahasa lianna), saluyu jeung katangtuan tugas.

Kompiler ieu ngubah kode sumber Bahasa Sunda jadi kode **Python** anu bisa langsung dijalankeun, ngaliwatan genep fase standar kompilasi:

```
Kode Sumber (.sunda)
        │
        ▼
   [1] LEXER  ──────────► Token-token
        │
        ▼
   [2] PARSER ──────────► AST (Abstract Syntax Tree)
        │
        ▼
   [3] SEMANTIC ANALYSIS ► Validasi tipe & simbol
        │
        ▼
   [4] OPTIMIZER ───────► AST nu dioptimasi
        │
        ▼
   [5] CODE GENERATOR ──► Kode Python
        │
        ▼
   [6] EXECUTION ───────► Hasil Output
```

---

## 2. Struktur Proyék

| File | Fungsi | Bobot Tugas |
|---|---|---|
| `lexer.py` | Analisis leksikal (tokenisasi) | 15% |
| `parser.py` | Analisis sintaksis (parsing → AST) | 15% |
| `ast_nodes.py` | Definisi struktur AST | 10% |
| `semantic.py` | Analisis semantik (validasi tipe & simbol) | 10% |
| `optimizer.py` | Optimasi kode (constant folding, dead code elimination) | 10% |
| `code_generator.py` | Generasi kode Python | 10% |
| `compiler.py` | Pipeline utama + program conto/demo | — |
| `test_compiler.py` | 19 uji otomatis pikeun sadaya fase | — |
| `conto.sunda` | Conto program lengkap dina Bahasa Sunda | — |
| `DOKUMENTASI.md` | Ieu dokumén — desain bahasa & grammar | 20% |

---

## 3. Désain Bahasa & Grammar (10%)

### 3.1 Filosofi Desain

Bahasa ieu nyokot kosa kata Basa Sunda pikeun sadaya *keyword* sangkan gampang dipikahartos ku panyatur basa Sunda, sedengkeun struktur sintaksisna nyonték gaya C/JavaScript (kurung kurawal `{}` pikeun blok, titik koma `;` pikeun statement).

### 3.2 Kosa Kata (Keywords)

| Keyword Sunda | Hartina | Cara Pakena |
|---|---|---|
| `nyieun` | mendéklarasikeun fungsi | `nyieun ngaran(param) { ... }` atawa `nyieun ngaran(angka param) { ... }` |
| `balikan` | `return` | `balikan ekspresi;` |
| `pami` | `if` | `pami (kaayaan) { ... }` |
| `tapi_pami` | `else if` | `tapi_pami (kaayaan) { ... }` |
| `silihna` | `else` | `silihna { ... }` |
| `salila` | `while` | `salila (kaayaan) { ... }` |
| `pikan ... dina` | `for ... in` (for-each) | `pikan (x dina daptar) { ... }` |
| `pikan` (gaya-C) | `for` 3-bagian | `pikan (i = 1; i <= 5; i = i + 1) { ... }` |
| `jeung` | `and` | `a jeung b` |
| `atawa` | `or` | `a atawa b` |
| `lain` | `not` | `lain a` |
| `eureun` | `break` | `eureun;` |
| `teraskeun` | `continue` | `teraskeun;` |
| `cetak` / `tampilkeun` / `print` | `print` | `cetak(ekspresi);` |
| `angka` | tipe integer | `angka x = 10;` |
| `tulisan` | tipe string | `tulisan s = "hai";` |
| `desimal` | tipe float | `desimal pi = 3.14;` |
| `bool` | tipe boolean | `bool b = bener;` |
| `daptar` | tipe array/list | `daptar arr = [1,2,3];` |
| `bener` / `salah` | `True` / `False` | — |
| `kosong` | `None` | — |

**Catetan:** Titik koma (`;`) sifatna **opsional** di tungtung statement — kode bisa ditulis tanpa `;` sapertos Python, atawa jeung `;` sapertos C/JavaScript.

### 3.3 Dua Gaya Loop `pikan`

Bahasa ieu ngadukung **dua gaya** keyword `pikan`, dibédakeun otomatis ku parser ngaliwatan deteksi titik-koma di jero kurung:

**Gaya 1 — For-each (iterasi daptar):**
```sunda
daptar arr = [10, 20, 30];
pikan (x dina arr) {
    cetak(x);
}
```

**Gaya 2 — Gaya-C (3 bagian: inisialisasi; kaayaan; langkah):**
```sunda
pikan (i = 1; i <= 5; i = i + 1) {
    cetak(i);
}
```
Internal-na, gaya-C ditarjamahkeun jadi struktur `while` Python sabab Python teu boga sintaksis for 3-bagian sapertos C.

### 3.4 Parameter Fungsi Bertipe (Opsional)

Parameter fungsi bisa ditulis polos (`nyieun f(a, b)`) atawa jeung anotasi tipe data anu diabaikeun ku parser (`nyieun f(angka a, tulisan b)`) — duanya sah sacara sintaksis, fungsina sarua.

### 3.5 Compound Assignment (`+=`, `-=`, `*=`, `/=`)

Operator assignment majemuk didukung pikeun nyingket panulisan `x = x OP y`:

```sunda
angka x = 10
x += 5    // sarua jeung: x = x + 5  → 15
x -= 3    // sarua jeung: x = x - 3  → 12
x *= 2    // sarua jeung: x = x * 2  → 24
x /= 4    // sarua jeung: x = x / 4  → 6.0
```

### 3.6 `cetak`/`tampilkeun` Jeung atawa Tanpa Kurung

Sarua sapertos titik koma, kurung pikeun `cetak`/`tampilkeun` ogé **opsional**:

```sunda
cetak("Halo dunya")        // gaya jeung kurung
tampilkeun "Halo dunya"    // gaya tanpa kurung
cetak f"Nilai: {x}", "extra"  // multi-argumen ogé bisa tanpa kurung
```

### 3.3 Grammar (Notasi BNF Disederhanakeun)

```bnf
<program>      ::= <statement>*

<statement>    ::= <deklarasi>
                 | <deklarasi_fungsi>
                 | <statement_pami>
                 | <statement_salila>
                 | <statement_pikan>
                 | <statement_balikan>
                 | <statement_cetak>
                 | <statement_ekspresi>
                 | "eureun" ";"
                 | "teraskeun" ";"

<deklarasi>    ::= <tipe_data> IDENTIFIER "=" <ekspresi> ";"
<tipe_data>    ::= "angka" | "tulisan" | "desimal" | "bool" | "daptar"

<deklarasi_fungsi> ::= "nyieun" IDENTIFIER "(" <parameter_list> ")" <blok>

<statement_pami>   ::= "pami" "(" <ekspresi> ")" <blok>
                       ("tapi_pami" "(" <ekspresi> ")" <blok>)*
                       ("silihna" <blok>)?

<statement_salila> ::= "salila" "(" <ekspresi> ")" <blok>
<statement_pikan>  ::= "pikan" "(" IDENTIFIER "dina" <ekspresi> ")" <blok>
<statement_balikan>::= "balikan" <ekspresi>? ";"
<statement_cetak>  ::= ("cetak"|"tampilkeun") "(" <argumen_list> ")"

<blok>         ::= "{" <statement>* "}"

<ekspresi>     ::= <atawa>
<atawa>        ::= <jeung> ("atawa" <jeung>)*
<jeung>        ::= <teu_sarua> ("jeung" <teu_sarua>)*
<teu_sarua>    ::= "lain" <bandingan> | <bandingan>
<bandingan>    ::= <tambah> (("=="|"!="|"<"|">"|"<="|">=") <tambah>)*
<tambah>       ::= <kali> (("+"|"-") <kali>)*
<kali>         ::= <sahiji> (("*"|"/"|"%"|"**") <sahiji>)*
<sahiji>       ::= ("-"|"+")? <utama>
<utama>        ::= NOMER | DESIMAL | TULISAN | "bener" | "salah" | "kosong"
                 | IDENTIFIER | IDENTIFIER "(" <argumen_list> ")"
                 | IDENTIFIER "[" <ekspresi> "]"
                 | "(" <ekspresi> ")" | "[" <ekspresi_list> "]"
```

### 3.4 Precedence Operator (ti handap ka luhur prioritas)

| Precedence | Operator | Asosiativitas |
|---|---|---|
| 1 (low) | `atawa` | kénca-ka-katuhu |
| 2 | `jeung` | kénca-ka-katuhu |
| 3 | `lain` | unary |
| 4 | `== != < > <= >=` | kénca-ka-katuhu |
| 5 | `+ -` (binary) | kénca-ka-katuhu |
| 6 | `* / % **` | kénca-ka-katuhu |
| 7 (high) | `-` `+` (unary) | katuhu-ka-kénca |

---

## 4. LEXER — Analisis Leksikal (15%)

Modul `lexer.py` ngubah string kode sumber jadi runtuyan **token** ngagunakeun regex anu digabungkeun (`token_spec`).

**Cara gawéna:**
1. Sadaya pola regex digabung jadi hiji pola ageung ngagunakeun grup ngaran (`(?P<NGARAN>pola)`).
2. `re.finditer()` ngajalankeun pencarian sapanjang string sumber sacara sekuensial.
3. Token `SPASI` jeung `KOMENTAR_*` di-*skip* (teu asup kana daptar token, tapi tetep dihitung pikeun nomer baris).
4. Token anu teu kakenal (`TEU_KANYAHO`) dilaporkeun jadi kasalahan leksikal.

**Catetan Penting (Bug nu Geus Dibenerkeun):**
Aslina, pola `KOMENTAR_SAJAJAR` (`//.*`) dikombinasikeun jeung flag global `re.DOTALL`, nu nyababkeun `.` ogé cocog jeung newline — hasilna komentar `//` "ngahakan" sakabéh sesa file saatos eta. Geus dibenerkeun jadi `//[^\n]*` (eksplisit teu kaasup newline).

Hasil tokenisasi disimpen dina struktur `Token(tipe, nilai, baris, kolom)` pikeun ngamungkinkeun *error reporting* anu akurat.

---

## 5. PARSER — Analisis Sintaksis (15%)

Modul `parser.py` ngagunakeun téhnik **Recursive Descent Parsing**, dimana unggal aturan grammar (BNF) jadi hiji method Python:

- `parse_ekspresi()` → `parse_atawa()` → `parse_jeung()` → ... → `parse_utama()`

Strategi ieu otomatis nanganan **precedence operator** ngaliwatan struktur fungsi nu bersarang (nested calls), conto: `parse_tambah_kurang()` ngapanggil `parse_kali_bagi()` heula saméméh ngolah `+`/`-`, sahingga `2 + 3 * 4` diparsing jadi `2 + (3 * 4)`, lain `(2+3) * 4`.

**Error recovery:** Mun kasalahan kapanggih, parser bakal *skip* nepi ka token `;` atawa `}` salajengna (téhnik *panic-mode recovery*) sangkan kasalahan séjén masih bisa dideteksi dina sakali jalan.

Hasil parsing nyaéta hiji **Program** node nu ngandung daptar **statement**, masing-masing ngawangun **Abstract Syntax Tree (AST)**.

---

## 6. AST — Abstract Syntax Tree (kabagian tina 40%/10%)

Modul `ast_nodes.py` ngadefinisikeun sadaya jenis node ngagunakeun `@dataclass`:

- **Literal**: `LiteralNomer`, `LiteralTulisan`, `LiteralBool`, `LiteralKosong`
- **Ekspresi**: `EkspresiDua` (binary), `EkspresiSahiji` (unary), `PanggilFungsi`, `AksesIndeks`, `EkspresiDaptar`
- **Statement**: `StatementEusian` (assignment), `StatementPami`, `StatementSalila`, `StatementPikan`, `DeklarasiFungsi`, `StatementBalikan`, `StatementCetak`

Unggal node boga method `tampilkeun()` pikeun visualisasi struktur tangkal sacara hierarkis, gunana pikeun debugging jeung dokumentasi.

---

## 7. SEMANTIC ANALYSIS — Analisis Semantik (10%)

Modul `semantic.py` ngajalankeun pengecekan saatos AST kabentuk, ngagunakeun **Tabel Simbol** (`TabelSimbol`) anu ngadukung *scoping* (variabel lokal jeung global).

**Pengecekan anu dilakukeun:**
1. **Deklarasi Variabel** — Variabel kudu didéklarasikeun saméméh dipaké.
2. **Deklarasi Fungsi** — Fungsi kudu aya saméméh dipanggil; jumlah argumen kudu cocog jeung jumlah parameter.
3. **Konsistensi Tipe Data** — Pami variabel didéklarasikeun jeung tipe eksplisit (`angka x = ...`), nilai nu di-assign kudu cocog jeung tipe eta.
4. **Kontéks Statement** — `balikan` ngan bisa dipaké di jero fungsi; `eureun`/`teraskeun` ngan bisa dipaké di jero loop.
5. **Fungsi Bawaan (Built-in)** — `cetak`, `tampilkeun`, jeung `print` didaptarkeun otomatis salaku fungsi bawaan sangkan teu kudu didéklarasikeun manual.

---

## 8. CODE OPTIMIZATION — Optimasi Kode (10%)

Modul `optimizer.py` ngajalankeun sababaraha téhnik optimasi klasik dina tingkat AST saméméh kode Python dihasilkeun:

| Téhnik | Conto |
|---|---|
| **Constant Folding** | `2 + 3 * 4` → `14` (diitung waktu kompilasi) |
| **Dead Code Elimination** | `pami (salah) { ... }` → blok dihapus lengkep |
| **Identity/Annihilation Laws** | `x + 0 → x`, `x * 1 → x`, `x * 0 → 0` |
| **String Constant Folding** | `"a" + "b"` → `"ab"` |

Unggal optimasi anu diterapkeun dicatet jeung ditampilkeun dina laporan kompilasi, mintonkeun transparansi prosés optimasi.

---

## 9. CODE GENERATION — Generasi Kode (10%)

Modul `code_generator.py` ngajadikeun AST (anu geus dioptimasi) jadi kode **Python** valid ngaliwatan *tree traversal* rekursif. Pemetaan utama:

| AST Sunda | Python |
|---|---|
| `StatementEusian` | `x = nilai` |
| `DeklarasiFungsi` | `def ngaran(param):` |
| `StatementPami` | `if/elif/else:` |
| `StatementSalila` | `while:` |
| `StatementPikan` | `for x in iterabel:` |
| `StatementCetak` | `print(...)` |
| operator `jeung`/`atawa` | `and`/`or` |

Kode Python anu dihasilkeun langsung dieksekusi ngagunakeun `exec()` pikeun mintonkeun hasil ahir program.

---

## 10. Conto Eksekusi

### Conto 1 — Faktorial Rekursif
```sunda
nyieun faktorial(n) {
    pami (n <= 1) {
        balikan 1;
    }
    balikan n * faktorial(n - 1);
}
cetak(faktorial(5));   // Output: 120
```

### Conto 2 — Kondisi Bercabang
```sunda
angka nilai = 85;
pami (nilai >= 80) {
    cetak("A");
} tapi_pami (nilai >= 65) {
    cetak("B");
} silihna {
    cetak("C");
}
// Output: A
```

### Conto 3 — Daptar (Array)
```sunda
daptar bilangan = [10, 20, 30];
cetak(bilangan[1]);   // Output: 20
```

---

## 11. Hasil Uji Coba

Sadaya 19 uji otomatis dina `test_compiler.py` **lulus 100%**, nyangkup:
- 4 uji lexer (token dasar, keyword, operator, string)
- 4 uji parser (deklarasi, fungsi, kondisi, loop)
- 2 uji semantik (deteksi variabel/fungsi teu dideklarasi)
- 2 uji optimizer (constant folding, dead code elimination)
- 7 uji generasi kode lengkep (fibonacci, faktorial, daptar, string, loop+array, nested fungsi, boolean/logika)

Program conto lengkep (`conto.sunda` — 100 baris) ogé geus diuji sacara *end-to-end*: kompilasi suksés, 378 token, 25 statement, tanpa kasalahan semantik, jeung output (faktorial, fibonacci, bilangan prima, klasifikasi nilai) sadayana cocog sacara matematis.

---

## 12. Cara Ngajalankeun

```bash
# Ngajalankeun program demo bawaan (pilihan 1-5)
python3 compiler.py 1

# Ngajalankeun file .sunda sorangan
python3 compiler.py conto.sunda

# Ngajalankeun sadaya uji otomatis
python3 test_compiler.py
```

---

## 13. Kasimpulan

Kompiler Mini Bahasa Sunda ieu suksés ngalaksanakeun sadaya genep fase kompilasi standar (lexer, parser, AST, semantic analysis, optimization, code generation) ngagunakeun 100% Python, jeung kosa kata anu nyokot Basa Sunda salaku idéntitas budaya lokal. Sadaya komponén geus diuji sacara komprehensif jeung suksés 100% dina 19 skenario uji coba.
