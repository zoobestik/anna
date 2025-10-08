#!/usr/bin/env sh

set -e

if ! command -v mdbook-epub >/dev/null 2>&1; then
  echo "mdbook-epub is not installed"
  exit 1
fi

SOURCE_DIR="$(pwd)/src/markdown/politkovskaya.novayagazeta.ru/pub"

if [ -f "$SOURCE_DIR/pub.md" ]; then
    cp -f "$SOURCE_DIR/pub.md" "$SOURCE_DIR/SUMMARY.md"
    rm -f "$SOURCE_DIR/pub.md"
fi

mdbook-epub -s
cp ./book/*.epub ./