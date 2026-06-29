#!/usr/bin/env bash
# ============================================================
#   UNINSTALLER KOMPILER MINI BAHASA SUNDA (Linux/macOS)
# ============================================================

echo "Ngahapus Kompiler Mini Bahasa Sunda..."
python3 -m pip uninstall sunda-compiler -y --break-system-packages 2>/dev/null || \
    python3 -m pip uninstall sunda-compiler -y
echo ""
echo "Réngsé."
