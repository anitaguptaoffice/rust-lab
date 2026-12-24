#!/usr/bin/env bash
# Prepare a local worktree or a disposable Ubuntu/Debian cloud machine.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

log() { printf '%s\n' "$*"; }
warn() { printf 'warning: %s\n' "$*" >&2; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

if [[ "$(id -u)" -eq 0 ]]; then
  as_root() { "$@"; }
elif command -v sudo >/dev/null 2>&1 && sudo -n true >/dev/null 2>&1; then
  as_root() { sudo -n "$@"; }
else
  as_root() {
    die "this step needs root or passwordless sudo: $*"
  }
fi

export PATH="/usr/local/cargo/bin:${CARGO_HOME:-$HOME/.cargo}/bin:$HOME/.cargo/bin:/usr/local/bin:$PATH"

need_cmd() {
  command -v "$1" >/dev/null 2>&1
}

pkg_installed() {
  dpkg-query -W -f='${Status}' "$1" 2>/dev/null | grep -q 'install ok installed'
}

APT_UPDATED=0
ensure_apt_lists() {
  if [[ "$APT_UPDATED" -eq 1 ]]; then
    return 0
  fi
  if ! need_cmd apt-get; then
    die "apt-get is required on Ubuntu/Debian"
  fi
  as_root apt-get update
  APT_UPDATED=1
}

install_pkg() {
  local pkg="$1"
  if pkg_installed "$pkg"; then
    log "apt: $pkg already installed"
    return 0
  fi
  ensure_apt_lists
  if ! apt-cache show "$pkg" >/dev/null 2>&1; then
    warn "package '$pkg' is not available in the configured apt sources; skipping"
    return 0
  fi
  log "apt: installing $pkg"
  as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "$pkg"
}

install_system_packages() {
  if ! need_cmd apt-get; then
    warn "apt-get not found; skipping system package installation"
    return 0
  fi

  local pkg
  for pkg in \
    build-essential \
    pkg-config \
    python3 \
    curl \
    ca-certificates \
    strace \
    time \
    bubblewrap \
    hyperfine
  do
    install_pkg "$pkg"
  done
}

ensure_rustup() {
  if need_cmd rustup; then
    log "rustup: $(rustup --version)"
    return 0
  fi

  if ! need_cmd curl; then
    install_pkg curl
    install_pkg ca-certificates
  fi
  need_cmd curl || die "curl is required to install rustup"

  log "rustup: installing"
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --default-toolchain none --profile minimal
  export PATH="$HOME/.cargo/bin:$PATH"
  need_cmd rustup || die "rustup installation finished but rustup is not on PATH"
}

ensure_rust_toolchain() {
  ensure_rustup

  if [[ -f "$ROOT/rust-toolchain.toml" ]]; then
    log "rustup: installing toolchain from rust-toolchain.toml"
    rustup show
  else
    log "rustup: installing stable with rustfmt and clippy"
    rustup toolchain install stable --profile default --component rustfmt --component clippy
    rustup default stable
  fi

  rustup component add rustfmt clippy
  need_cmd rustc || die "rustc is not available after toolchain setup"
  need_cmd cargo || die "cargo is not available after toolchain setup"
  rustc --version
  cargo --version
}

# Migration tools are optional for projects that only need Cargo.
ensure_rust_anything() {
  local version
  if ! need_cmd rust-anything; then
    if ! need_cmd node || ! need_cmd npm || ! node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 18 ? 1 : 0)'; then
      warn "rust-anything requires Node.js 18+ and npm"
      return 1
    fi
    local prefix
    prefix="$(npm prefix -g)" || return 1
    if [[ -w "$prefix" && -w "$prefix/lib/node_modules" ]]; then
      npm install --global rust-anything@6.4.0 || return 1
    else
      npm install --global --prefix "$HOME/.local" rust-anything@6.4.0 || return 1
    fi
  fi
  version="$(rust-anything --version)" || return 1
  log "$version"
  [[ "$version" =~ (^|[[:space:]])v?6[.]4[.]0$ ]]
}

setup_local() {
  local version
  version="$(sed -n 's/^channel = "\([^"]*\)"/\1/p' rust-toolchain.toml)"
  [[ -n "$version" ]] || die "Expected a pinned Rust version in rust-toolchain.toml"
  if need_cmd rustup; then
    # Rustup reads rust-toolchain.toml and prepares missing components.
    rustup show
  fi
  need_cmd rustc && need_cmd cargo || die "Install rustup from https://rustup.rs and rerun local setup."
  [[ "$(rustc --version)" == "rustc $version "* ]] || die "Expected Rust $version. Check PATH and rustup overrides."
  cargo fmt --version
  cargo clippy --version
}

setup_cloud() {
  export PATH="$HOME/.local/bin:$PATH"
  install_system_packages
  ensure_rust_toolchain
  case "${RUST_ANYTHING:-auto}" in
    auto) ensure_rust_anything || warn "rust-anything 6.4.0 unavailable. Continuing without migration tools." ;;
    0) ;;
    1) ensure_rust_anything || die "rust-anything 6.4.0 is required. Check npm and PATH." ;;
    *) die "RUST_ANYTHING must be auto, 0 or 1" ;;
  esac
}

case "$#:${1:-}" in
  1:--local) setup_local ;;
  0:) setup_cloud ;;
  *) die "Usage: ./scripts/setup-env.sh [--local]" ;;
esac
cargo fetch --locked
cargo build --locked --workspace
