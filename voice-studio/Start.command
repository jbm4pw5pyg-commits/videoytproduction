#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
trap 'echo "Start fehlgeschlagen. Die Meldung oben zeigt den Grund."; read -r -p "Eingabetaste zum Schließen … " _ || true' ERR
if [[ ! -x .venv/bin/python || ! -f .venv/tonspur-ready ]]; then
  echo 'Tonspur · Ersteinrichtung mit Python 3.12 und Kokoro. Dafür ist Internet nötig.'
  case "$(uname -m)" in
   arm64) arch=aarch64; digest=3f61099e261e449527141dbf125629fab33ad696468c8c90cebbac40185a306c ;;
   x86_64) arch=x86_64; digest=76638fdcfa91357858771551a1c88de1f7c3b270b33ab1866f8a0618d9e442d8 ;;
   *) echo 'Unbekannter Mac-Prozessor.'; exit 1 ;;
  esac
  mkdir -p .local
  dir="uv-$arch-apple-darwin"
  curl -fL --retry 3 --proto '=https' --proto-redir '=https' -o .local/uv.tar.gz "https://github.com/astral-sh/uv/releases/download/0.8.22/$dir.tar.gz"
  echo "$digest  .local/uv.tar.gz" | shasum -a 256 -c -
  tar -xzf .local/uv.tar.gz -C .local "$dir/uv"
  export UV_PYTHON_INSTALL_DIR="$PWD/.local/python"
  ".local/$dir/uv" venv --allow-existing --python 3.12 .venv
  ".local/$dir/uv" pip install --python .venv/bin/python -r requirements.txt
  .venv/bin/python setup_models.py
  .venv/bin/python samples.py
  touch .venv/tonspur-ready
fi
echo 'Das Studio öffnet sich im Browser. Zum Beenden im Terminal Ctrl+C drücken.'
.venv/bin/python server.py --open
