"""
Kompiler Mini Bahasa Sunda
==========================
Kompiler pikeun basa pamrograman murni Sunda (jeung sinonim dialek
Wewengkon Kuningan-Cilimus), nu ngahasilkeun kode Python tina kode
sumber Sunda.

Conto pamakéan:

    from sunda_compiler import Compiler

    compiler = Compiler()
    compiler.jalankeun(kode_sumber)

Atawa ti command line, sanggeus diinstal:

    sunda program.sunda
"""

from .compiler import Compiler
from .lexer import Lexer, Token
from .parser import Parser, KasalahanParser
from .semantic import AnalisSemantik
from .optimizer import Optimizer
from .code_generator import GeneratorKode

__version__ = "1.0.0"
__all__ = [
    "Compiler", "Lexer", "Token", "Parser", "KasalahanParser",
    "AnalisSemantik", "Optimizer", "GeneratorKode",
]
