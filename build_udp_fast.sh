#!/usr/bin/env bash
# Build the optional _udp_fast C speed-up module for the current Python.
#
# Usage:
#   ./build_udp_fast.sh            # build & install for the running python3
#   CC=clang ./build_udp_fast.sh
#
# On Android the shared library cannot be loaded from /storage (the linker
# namespace forbids it), so it is installed into the Python user
# site-packages instead, which lives under /data and loads fine.
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
CC="${CC:-clang}"

command -v "$PY" >/dev/null || { echo "python3 not found. Run: pkg install python" >&2; exit 1; }
command -v "$CC" >/dev/null || { echo "clang not found. Run: pkg install clang" >&2; exit 1; }

EXT="$("$PY" -c 'import sysconfig; print(sysconfig.get_config_var("EXT_SUFFIX"))')"
INCLUDES="$("$PY" -c 'import sysconfig; print("-I" + sysconfig.get_path("include") + " -I" + sysconfig.get_path("platinclude"))')"
LDFLAGS="$("$PY" -c 'import sysconfig; print(sysconfig.get_config_var("LDFLAGS") or "")') -lpython$("$PY" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"

# On Android, native libs only load from app-owned paths (under /data),
# never from shared storage (/storage/emulated/0).
OUT_DIR="$PWD"
IS_ANDROID="$("$PY" - <<'EOF'
import os, sys
print(1 if (sys.platform == "android" or os.environ.get("ANDROID_ROOT") or os.environ.get("ANDROID_DATA")) else 0)
EOF
)"
if [ "$IS_ANDROID" = "1" ]; then
  case "$PWD" in
    /storage/*)
      OUT_DIR="$("$PY" -c 'import site; print(site.getusersitepackages())')"
      mkdir -p "$OUT_DIR"
      ;;
  esac
fi

OUT="$OUT_DIR/_udp_fast$EXT"
if [ "$OUT_DIR" != "$PWD" ]; then
  # A stale copy next to the sources would shadow the loadable one (and fail to load).
  rm -f "$PWD"/_udp_fast*.so
fi
# shellcheck disable=SC2086
"$CC" -O3 -shared -fPIC $INCLUDES _udp_fast.c -lm $LDFLAGS -o "$OUT"
echo "Built: $OUT"
"$PY" -c "import _udp_fast; print('_udp_fast loads OK')" 2>/dev/null || \
  echo "Note: restart Python in a new shell if the module was just installed."
