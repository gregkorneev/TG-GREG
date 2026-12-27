#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
CMAKE=${CMAKE:-$(command -v cmake || echo /Applications/CMake.app/Contents/bin/cmake)}
WORK=$(mktemp -d "${TMPDIR:-/tmp}/durovlab.XXXXXX")
echo "Build directory $WORK"
mkdir -p "$WORK/src"
tar -xzf sources/rlottie.tar.gz -C "$WORK/src" --strip-components 1
"$CMAKE" -S "$WORK/src" -B "$WORK/build" -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
  -DCMAKE_EXPORT_NO_PACKAGE_REGISTRY=ON -DLOTTIE_MODULE=ON -DLOTTIE_CACHE=OFF \
  -DLOTTIE_THREAD=OFF -DCMAKE_BUILD_TYPE=Release \
  "-DCMAKE_CXX_FLAGS=-U__ARM_NEON__ -Wno-error=sign-compare -Wno-error=unused-result"
"$CMAKE" --build "$WORK/build" --target rlottie -j 6
cp -L "$WORK/build/librlottie.dylib" tools/librlottie.dylib
RUSTC=${RUSTC:-rustc}
mkdir "$WORK/tlo"
tar -xzf sources/tlottie.tar.gz -C "$WORK/tlo" --strip-components 1
"$RUSTC" --version
"$RUSTC" --crate-name tlottie --edition=2021 --crate-type cdylib -O \
    --cfg 'feature="cpu"' --cfg 'feature="std"' --cfg 'feature="c-api"' \
    "$WORK/tlo/src/lib.rs" -o tools/libtlottie.dylib
