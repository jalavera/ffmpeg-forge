#!/bin/bash
# install_ai_runtime_macos.sh - AI runtime of FFmpeg Forge for Intel Macs (OpenModelDB, Stem Studio, AI Denoiser).
# Plain text: you can read it before running it. FFmpeg Forge copies it into the AI-Denoiser folder and runs it in Terminal
# when you accept the installation. It can also be run by hand from the "installers" folder of the package.
# Nothing is installed outside the FFmpeg Forge folder: deleting AI-Denoiser and AI-Shared removes everything.
# PyTorch 2.2.2 is the last version published for Intel Macs.
cd "$(dirname "$0")" || exit 1
if [ "$(basename "$PWD")" = installers ]; then mkdir -p ../AI-Denoiser && cd ../AI-Denoiser || exit 1; fi
FORGE_SHARED="${FORGE_SHARED:-$(dirname "$PWD")/AI-Shared}"
UV_VER=0.13.10
UV_SHA=153e03197588204c04fc4c81cc4bafbfa4280222a385e4ee36a87aeec0ae63b4
MODEL=scunet_color_real_psnr.pth
MODEL_SHA=fa78899ba2caec9d235a900e91d96c689da71c42029230c2028b00f09f809c2e
rm -f .install-result
finish() { [ -e .install-result ] || echo "${1:-1}" > .install-result; }
trap 'finish 1' EXIT
trap 'finish 1; exit 1' HUP INT TERM
pause() { [ -n "$FORGE_UNATTENDED" ] || read -r -p 'Press Enter to close...' _; }
fail() { echo; echo "Installation failed: $1"; echo 'Check your internet connection and try again: what is already downloaded is kept.'; finish 1; pause; exit 1; }
check() { echo "$2  $1" | shasum -a 256 -c - >/dev/null; }

echo '============================================================'
echo ' AI runtime of FFmpeg Forge for Intel Macs'
echo " Folder: $PWD"
echo ' Downloads: Python 3.12, PyTorch 2.2.2, the model loaders and'
echo ' the SCUNet denoiser (72 MB). About 500 MB in all.'
echo '============================================================'
[ "$(uname -m)" = x86_64 ] || fail 'this package is for Intel Macs.'
export UV_PYTHON_INSTALL_DIR="$FORGE_SHARED/python" UV_CACHE_DIR="$FORGE_SHARED/cache" UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5
mkdir -p uv models "$FORGE_SHARED" || fail 'the folder cannot be written.'

if [ ! -x uv/uv ]; then
  echo "[1/4] Downloading uv $UV_VER..."
  curl -LSf --proto '=https' --tlsv1.2 --retry 3 -o uv.tar.gz "https://github.com/astral-sh/uv/releases/download/$UV_VER/uv-x86_64-apple-darwin.tar.gz" || fail 'uv could not be downloaded.'
  check uv.tar.gz "$UV_SHA" || { rm -f uv.tar.gz; fail 'the uv download is damaged.'; }
  tar -xzf uv.tar.gz -C uv --strip-components=1 || fail 'uv could not be extracted.'
  rm -f uv.tar.gz
fi

echo '[2/4] Python 3.12...'
if ! venv/bin/python -c 'import sys' >/dev/null 2>&1; then
  rm -rf venv
  uv/uv venv --managed-python --python 3.12 venv || fail 'Python could not be installed.'
fi

echo '[3/4] PyTorch and the model loaders...'
uv/uv pip install --python venv/bin/python --only-binary :all: \
  torch==2.2.2 torchvision==0.17.2 numpy==1.26.4 einops==0.8.2 timm==1.0.32 safetensors==0.8.0 \
  spandrel==0.4.2 spandrel_extra_arches==0.2.0 onnx==1.24.0 onnxruntime==1.23.2 || fail 'the Python packages could not be installed.'

echo '[4/4] SCUNet model...'
if ! { [ -f "$MODEL" ] && check "$MODEL" "$MODEL_SHA"; }; then
  curl -LSf --proto '=https' --tlsv1.2 --retry 3 -o "$MODEL.part" "https://github.com/cszn/KAIR/releases/download/v1.0/$MODEL" || fail 'the model could not be downloaded.'
  check "$MODEL.part" "$MODEL_SHA" || { rm -f "$MODEL.part"; fail 'the model download is damaged.'; }
  mv -f "$MODEL.part" "$MODEL"
fi

venv/bin/python -c "import torch, torchvision, spandrel, spandrel_extra_arches, onnxruntime as o; print('PyTorch', torch.__version__, '| ONNX Runtime', o.__version__, '| processor,', torch.get_num_threads(), 'threads')" || fail 'PyTorch does not start.'
finish 0
echo; echo 'The AI runtime is installed. You can close this window and go back to FFmpeg Forge.'
pause
exit 0
