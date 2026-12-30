#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dev="$HOME/Library/Application Support/AI Psyche/development"
export FLUTTER_ROOT="${FLUTTER_ROOT:-$dev/flutter}" PUB_CACHE="${PUB_CACHE:-$dev/pub-cache}"
export CARGO_HOME="${CARGO_HOME:-$dev/cargo}" RUSTUP_HOME="${RUSTUP_HOME:-$dev/rustup}"
export PATH="$FLUTTER_ROOT/bin:$CARGO_HOME/bin:$PATH" FLUTTER_SUPPRESS_ANALYTICS=true DART_SUPPRESS_ANALYTICS=true CI=true
export CARGO_ENCODED_RUSTFLAGS="--remap-path-prefix=$HOME=/builder"
cargo build --manifest-path ../../Cargo.toml --release --locked --offline -p psyche-importer
flutter --suppress-analytics pub get --offline
flutter --suppress-analytics assemble --output=build/engine -dTargetPlatform=darwin -dBuildMode=release -dDarwinArchs=arm64 -dTargetFile=lib/main.dart -dTreeShakeIcons=false -dDartObfuscation=false -dTrackWidgetCreation=false release_macos_bundle_flutter_assets
app="${PSYCHE_APP_OUT:-$dev/../desktop}/AI Psyche.app"
dest="$app/Contents"
if [[ "${PSYCHE_DISTRIBUTION:-0}" == 1 && -e "$app" ]]; then
    echo "Utilise un dossier de livraison neuf." >&2
    exit 1
fi
mkdir -p "$dest/MacOS" "$dest/Frameworks" "$dest/Resources/engine/target/release"
cp macos/Info.plist "$dest/"
for fw in App FlutterMacOS; do
    ditto --noextattr --norsrc "build/engine/$fw.framework" "$dest/Frameworks/$fw.framework"
    codesign --force --sign - "$dest/Frameworks/$fw.framework"
done
cp ../../target/release/psyche-importer "$dest/Resources/engine/target/release"
if [[ "${PSYCHE_DISTRIBUTION:-0}" == 1 ]]; then
    "$PYTHON" -B ../ports/mac.py "$dest/Resources"
else
    rsync -a --exclude '__pycache__' ../../reports ../../psychology "$dest/Resources/engine/"
fi
clang -arch arm64 -mmacosx-version-min=14.0 -fobjc-arc -fmodules -Fbuild/engine -framework Cocoa -framework UniformTypeIdentifiers -framework FlutterMacOS -Wl,-rpath,@executable_path/../Frameworks macos/main.m -o "$dest/MacOS/Psyche"
codesign --force --sign - "$app"
codesign --verify --deep --strict "$app"
