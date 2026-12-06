#!/bin/sh
# farmctl installer — works on Linux and Termux (Android).
# Installs farmctl from the canonical NRAEnterprises/farmctl repository.

set -eu

REPO_URL="${FARMCTL_REPO_URL:-https://github.com/NRAEnterprises/farmctl/archive/refs/heads/main.tar.gz}"

have_cmd() {
    command -v "$1" >/dev/null 2>&1
}

download() {
    url="$1"
    output="$2"
    if have_cmd curl; then
        curl -fsSL "$url" -o "$output"
    elif have_cmd wget; then
        wget -qO "$output" "$url"
    else
        echo "curl or wget is required to install farmctl." >&2
        exit 1
    fi
}

find_python() {
    for candidate in python3.15 python3.14 python3 python; do
        if have_cmd "$candidate" && "$candidate" -c 'import sys; raise SystemExit(sys.version_info < (3, 14))'; then
            echo "$candidate"
            return 0
        fi
    done
    echo "Python 3.14 or newer is required. Install a supported Python and retry." >&2
    exit 1
}

main() {
    PY="$(find_python)"
    echo "Using interpreter: $("$PY" --version 2>&1) ($PY)"

    TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/farmctl-install.XXXXXX")"
    trap 'rm -rf "$TMP_DIR"' EXIT INT TERM

    archive="$TMP_DIR/farmctl.tar.gz"
    download "$REPO_URL" "$archive"
    tar -xzf "$archive" -C "$TMP_DIR"
    src_dir="$(find "$TMP_DIR" -maxdepth 1 -type d -name 'farmctl-*' | head -n 1)"
    if [ -z "$src_dir" ]; then
        echo "Could not locate extracted package source directory." >&2
        exit 1
    fi

    # PEP 508 direct dependencies install the required autopath and cloud-restore
    # packages from their canonical repositories. Git is required by pip for these.
    if ! have_cmd git; then
        echo "git is required to install farmctl's Git-based dependencies (autopath and cloud-restore)." >&2
        exit 1
    fi
    "$PY" -m pip install --user "$src_dir"

    echo
    echo "farmctl installed. Verifying CLI and required packages..."
    "$PY" -c 'import autopath, cloud_restore, farmctl; print("Dependencies verified.")'
    echo
    echo "Next steps:"
    echo "  farmctl configure     # set backend + remote, once"
    echo "  farmctl integrations  # select integrations"
    echo "  farmctl scan <target> --type ssh|adb"
    echo "  farmctl backup"
}

main "$@"
