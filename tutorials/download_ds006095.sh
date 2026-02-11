#!/usr/bin/env bash
# Download OpenNeuro dataset ds006095 to a separate directory.
# Data is stored separately so PhysioNet results can be compared with ds006095.
#
# Usage:
#   ./download_ds006095.sh [target_dir]
#   If target_dir is omitted, uses gedai/data/ds006095-download/
#
# Options: use one of the methods below (edit or set METHOD).

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_TARGET="${SCRIPT_DIR}/../data/ds006095-download"
TARGET="${1:-$DEFAULT_TARGET}"
DS="ds006095"
VERSION="1.0.0"

echo "Target directory: $TARGET"
mkdir -p "$TARGET"

# -----------------------------------------------------------------------------
# Method 1: AWS S3 (good for large datasets or unstable connections)
# Requires: aws cli (pip install awscli / brew install awscli)
# -----------------------------------------------------------------------------
download_s3() {
  echo "Downloading $DS via AWS S3 sync (no sign-in required)..."
  aws s3 sync --no-sign-request "s3://openneuro.org/${DS}" "$TARGET/"
  echo "Done. Data in: $TARGET"
}

# -----------------------------------------------------------------------------
# Method 2: Deno + OpenNeuro CLI
# Requires: deno (https://deno.land)
# -----------------------------------------------------------------------------
download_deno() {
  echo "Downloading $DS via Deno OpenNeuro CLI..."
  # deno run -A jsr:@openneuro/cli login   # run once if needed
  deno run -A "jsr:@openneuro/cli" download --version "$VERSION" "$DS" "$TARGET/"
  echo "Done. Data in: $TARGET"
  echo "For annexed files: cd $TARGET && datalad get [PATH]"
}

# -----------------------------------------------------------------------------
# Method 3: DataLad (from GitHub)
# Requires: datalad, git-annex
# -----------------------------------------------------------------------------
download_datalad() {
  echo "Installing $DS via DataLad from GitHub..."
  if [[ -d "$TARGET" && -d "$TARGET/.git" ]]; then
    echo "Directory already a DataLad clone; updating..."
    cd "$TARGET" && datalad update && cd -
  else
    [[ -d "$TARGET" ]] && rm -rf "$TARGET"
    datalad install "https://github.com/OpenNeuroDatasets/${DS}.git" "$TARGET"
  fi
  echo "Done. To get file contents: cd $TARGET && datalad get [PATH]"
}

# -----------------------------------------------------------------------------
# Run: default to S3; set METHOD=deno or METHOD=datalad to use another
# -----------------------------------------------------------------------------
METHOD="${METHOD:-s3}"
case "$METHOD" in
  s3)        download_s3 ;;
  deno)      download_deno ;;
  datalad)   download_datalad ;;
  *)
    echo "Unknown METHOD=$METHOD. Use s3, deno, or datalad."
    echo "Example: METHOD=datalad $0 $TARGET"
    exit 1
    ;;
esac
