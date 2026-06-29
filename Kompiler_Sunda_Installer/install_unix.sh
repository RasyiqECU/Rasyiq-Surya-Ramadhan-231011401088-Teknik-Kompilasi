#!/usr/bin/env bash
# ============================================================
#   INSTALLER KOMPILER MINI BAHASA SUNDA
#   Pikeun sistem operasi Linux / macOS
# ============================================================
# Cara pamakéan:
#   chmod +x install_unix.sh
#   ./install_unix.sh

set -e

echo "============================================================"
echo "  INSTALLER KOMPILER MINI BAHASA SUNDA v1.0.0"
echo "  (Dialek Wewengkon Kuningan - Cilimus)"
echo "============================================================"
echo ""

# Cek Python 3 geus kainstal atawa can
if ! command -v python3 &> /dev/null; then
    echo "[GAGAL] Python 3 teu kapendak di sistem ieu."
    echo ""
    echo "Mangga instal Python 3 heula:"
    echo "  - Ubuntu/Debian : sudo apt install python3 python3-pip"
    echo "  - macOS (brew)  : brew install python3"
    echo ""
    exit 1
fi

echo "[1/3] Python kapendak, mariksa vérsi..."
python3 --version
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[2/3] Nginstal Kompiler Mini Bahasa Sunda..."

# Coba sababaraha cara nginstal, ti nu pang-standar nepi ka fallback,
# sabab sababaraha sistem (Debian/Ubuntu anyar, sistem "externally-managed")
# merlukeun --break-system-packages, sedengkeun sistem lianna malah nolak
# flag éta. set -e dipaéhkeun samentara di blok ieu sangkan unggal
# percobaan teu langsung ngeureunkeun script lamun gagal.
set +e
python3 -m pip install -e "$SCRIPT_DIR" --no-build-isolation --quiet 2>/tmp/sunda_install_err.log
STATUS=$?

if [ $STATUS -ne 0 ]; then
    echo "  (Nyobian deui jeung --break-system-packages...)"
    python3 -m pip install -e "$SCRIPT_DIR" --no-build-isolation --break-system-packages --quiet 2>/tmp/sunda_install_err.log
    STATUS=$?
fi

if [ $STATUS -ne 0 ]; then
    echo "  (Nyobian deui jeung --user...)"
    python3 -m pip install -e "$SCRIPT_DIR" --no-build-isolation --user --quiet 2>/tmp/sunda_install_err.log
    STATUS=$?
fi
set -e

if [ $STATUS -ne 0 ]; then
    echo ""
    echo "[GAGAL] Sadaya cara nginstal teu suksés. Detil kasalahan:"
    cat /tmp/sunda_install_err.log
    echo ""
    echo "Saran: jalankeun manual ngagunakeun virtual environment:"
    echo "  python3 -m venv .venv"
    echo "  source .venv/bin/activate"
    echo "  pip install -e \"$SCRIPT_DIR\""
    exit 1
fi

echo ""
echo "[3/3] Mariksa instalasi..."
if command -v sunda &> /dev/null; then
    echo "  Command 'sunda' geus sadia."
else
    echo "  [Peringatan] Command 'sunda' teu kapendak di PATH."
    echo "  Coba jalankeun jeung: python3 -m sunda_compiler"
fi

echo ""
echo "============================================================"
echo "  INSTALASI RENGSE!"
echo "============================================================"
echo ""
echo "Cara pamakéan:"
echo "  sunda nama_file.sunda          (ngajalankeun file Sunda)"
echo "  python3 -m sunda_compiler      (mode interaktif)"
echo ""
echo "Conto:"
echo "  sunda conto.sunda"
echo ""
