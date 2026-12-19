#!/bin/bash
# Keep the original suite away from real credentials and session databases.
set -eu
binary=$(realpath "$1")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/home" "$tmp/scratch"
env -i HOME="$tmp/home" PATH="$PATH" LANG=C.UTF-8 TERM=xterm-256color TMPDIR="$tmp/scratch" bash tests/e2e.sh "$binary"
