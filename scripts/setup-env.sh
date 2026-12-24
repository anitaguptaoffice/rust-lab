#!/usr/bin/env bash
# Idempotent Ubuntu/Debian bootstrap for Rust Lab Cloud Agents and local machines.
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

npm_global_root() {
  npm root -g 2>/dev/null || true
}

native_rust_anything_bin() {
  local root key candidate
  root="$(npm_global_root)"
  case "$(uname -m)" in
    x86_64) key="linux-x64" ;;
    aarch64|arm64) key="linux-arm64" ;;
    *) key="" ;;
  esac
  for candidate in \
    ${root:+"$root/rust-anything/binaries/$key/rust-anything"} \
    ${key:+"/usr/lib/node_modules/rust-anything/binaries/$key/rust-anything"} \
    ${key:+"/lib/node_modules/rust-anything/binaries/$key/rust-anything"}
  do
    if [[ -n "$candidate" && -x "$candidate" ]]; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

npm_global_bin() {
  local prefix candidate native
  if native="$(native_rust_anything_bin)"; then
    printf '%s\n' "$native"
    return 0
  fi
  prefix="$(npm prefix -g 2>/dev/null || true)"
  for candidate in \
    ${prefix:+"$prefix/bin/rust-anything"} \
    /usr/local/bin/rust-anything \
    /usr/bin/rust-anything \
    /bin/rust-anything
  do
    if [[ -n "$candidate" && -e "$candidate" ]]; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

npm_global_writable() {
  local root parent
  root="$(npm_global_root)"
  [[ -n "$root" ]] || return 1
  if [[ -d "$root" ]]; then
    [[ -w "$root" ]]
    return
  fi
  parent="$(dirname "$root")"
  [[ -d "$parent" && -w "$parent" ]]
}

link_on_path() {
  local src="$1"
  local dest="/usr/local/bin/rust-anything"
  if [[ -e "$dest" && "$(readlink -f "$dest")" == "$(readlink -f "$src")" ]]; then
    return 0
  fi
  if [[ -w /usr/local/bin ]]; then
    ln -sfn "$src" "$dest"
  else
    as_root ln -sfn "$src" "$dest"
  fi
}

ensure_rust_anything() {
  if ! need_cmd npm; then
    die "npm is missing. Install Node.js 18+ and npm, then rerun ./scripts/setup-env.sh (preferred: npm install -g rust-anything)"
  fi
  if ! need_cmd node; then
    die "node is missing. rust-anything requires Node.js >= 18"
  fi

  local node_major
  node_major="$(node -p "process.versions.node.split('.')[0]")"
  if [[ "$node_major" -lt 18 ]]; then
    die "rust-anything requires Node.js >= 18; found $(node --version). Upgrade Node.js, then rerun"
  fi

  if native_rust_anything_bin >/dev/null || need_cmd rust-anything; then
    log "rust-anything: already installed"
  else
    log "rust-anything: installing with npm install -g rust-anything"
    if npm_global_writable; then
      npm install -g rust-anything
    else
      log "rust-anything: npm global prefix is not writable; installing with root/sudo"
      as_root env "PATH=$PATH" npm install -g rust-anything
    fi
  fi

  local bin=""
  if bin="$(npm_global_bin)"; then
    :
  elif need_cmd rust-anything; then
    bin="$(command -v rust-anything)"
  else
    die "rust-anything installed but the binary was not found; check npm prefix -g and PATH"
  fi

  link_on_path "$bin"
  hash -r
  export PATH="/usr/local/bin:$PATH"
  need_cmd rust-anything || die "rust-anything is installed at $bin but is not callable on PATH"
  rust-anything --version
}

ensure_cursor_agent() {
  # doctor checks $HOME/.cursor, not the project .cursor/ tree.
  # setup --agent cursor keeps other Cursor settings and is safe to rerun.
  need_cmd rust-anything || die "rust-anything is required before Cursor agent setup"
  log "rust-anything: registering Cursor MCP server and skill"
  rust-anything setup --agent cursor
}

print_summary() {
  log ""
  log "=== tool versions ==="
  local tool
  for tool in rustc cargo rustup rustfmt clippy-driver node npm python3 rust-anything hyperfine strace bwrap; do
    if need_cmd "$tool"; then
      printf '%-16s %s\n' "$tool" "$("$tool" --version 2>/dev/null | head -n 1)"
    else
      printf '%-16s %s\n' "$tool" "MISSING"
    fi
  done
  if [[ -x /usr/bin/time ]]; then
    printf '%-16s %s\n' "/usr/bin/time" "$(/usr/bin/time --version 2>/dev/null | head -n 1)"
  else
    printf '%-16s %s\n' "/usr/bin/time" "MISSING"
  fi
}

install_system_packages
ensure_rust_toolchain
ensure_rust_anything
ensure_cursor_agent
print_summary
