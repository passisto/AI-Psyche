#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${PORTS:?}" "${PYTHON:?}"
export PYTHONPATH="$PORTS/utils"
export CARGO_ENCODED_RUSTFLAGS="--remap-path-prefix=$HOME=/builder"
mkdir -p "$PORTS"/{ssl,fonts,bin}
tar -xOf "$PORTS/ssl.deb" data.tar.xz | tar -xf - -C "$PORTS/ssl"
tar -xOf "$PORTS/fonts.deb" data.tar.xz | tar -xf - -C "$PORTS/fonts"
tar -xOf "$PORTS/fonts-extra.deb" data.tar.xz | tar -xf - -C "$PORTS/fonts"
ln -sf ../x86_64-linux-gnu/openssl/opensslconf.h "$PORTS/ssl/usr/include/openssl/opensslconf.h"
ln -sf ../x86_64-linux-gnu/openssl/configuration.h "$PORTS/ssl/usr/include/openssl/configuration.h"
cat > "$PORTS/bin/zigcc" <<'EOF'
#!/bin/bash
args=()
for arg in "$@"; do
    case "$arg" in
        -lgcc_s) args+=("-lunwind");;
        --target=x86_64-unknown-linux-gnu|-Wl,-Bdynamic|-Wl,-Bstatic) ;;
        *) args+=("$arg");;
    esac
done
exec "$PORTS/zig/ziglang/zig" cc -target x86_64-linux-gnu.2.35 "${args[@]}"
EOF
cat > "$PORTS/bin/zigar" <<'EOF'
#!/bin/bash
exec "$PORTS/zig/ziglang/zig" ar "$@"
EOF
chmod +x "$PORTS/bin/zigcc" "$PORTS/bin/zigar"
export AR_x86_64_unknown_linux_gnu="$PORTS/bin/zigar"
export CC_x86_64_unknown_linux_gnu="$PORTS/bin/zigcc"
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$PORTS/bin/zigcc"
export OPENSSL_INCLUDE_DIR="$PORTS/ssl/usr/include" OPENSSL_LIB_DIR="$PORTS/ssl/usr/lib/x86_64-linux-gnu"
export ZIG_GLOBAL_CACHE_DIR="$PORTS/zig-cache"
cargo build --offline --locked --target x86_64-unknown-linux-gnu --release -p psyche-importer
"$PYTHON" -c 'import zstandard,sys; zstandard.ZstdDecompressor().copy_stream(sys.stdin.buffer,sys.stdout.buffer)' < "$PORTS/openssl.zst" | tar -xf - -C "$PORTS"
toolchain="$PORTS/llvm-mingw-20261215-ucrt-macos-universal"
if [[ ! -x "$toolchain/bin/x86_64-w64-mingw32-clang" ]]; then
    tar -xf "$toolchain.tar.xz" -C "$PORTS"
fi
export PATH="$toolchain/bin:$PATH"
export CC_x86_64_pc_windows_gnullvm=x86_64-w64-mingw32-clang
export AR_x86_64_pc_windows_gnullvm=llvm-ar
export CARGO_TARGET_X86_64_PC_WINDOWS_GNULLVM_LINKER=x86_64-w64-mingw32-clang
export OPENSSL_INCLUDE_DIR="$PORTS/mingw64/include" OPENSSL_LIB_DIR="$PORTS/mingw64/lib"
cargo build --offline --locked --target x86_64-pc-windows-gnullvm --release -p psyche-importer
