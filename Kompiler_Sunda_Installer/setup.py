"""Fallback setup.py pikeun pip versi heubeul anu can pinuh ngadukung pyproject.toml."""

from setuptools import setup, find_packages

setup(
    name="sunda-compiler",
    version="1.0.0",
    description="Kompiler Mini Bahasa Sunda (dialek Wewengkon Kuningan-Cilimus)",
    packages=find_packages(),
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "sunda=sunda_compiler.compiler:main",
        ],
    },
)
