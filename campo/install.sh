#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source jdk.sh
mkdir -p ../.deps/{cache,lib,bin}
cd ../.deps
build=$(mktemp -d ./compile.XXXXXXXX)
trap 'rm -rf -- "$build"' EXIT

fetch() {
    local file="cache/$1"
    if [[ ! -s "$file" ]]; then
        curl -fsSL --retry 3 "$2" -o "$build/download"
        mv "$build/download" "$file"
    fi
    printf '%s  %s\n' "$3" "$file" | { if command -v sha256sum >/dev/null; then sha256sum -c -; else shasum -a 256 -c -; fi; }
}
fetch kernel.tar.gz https://codeload.github.com/SIDRePUJ/KernelBESA/tar.gz/1ea50462ae39d14b201aefcefb336f1f2491435b 1a5a20df4cb29735e829bd2e21415d2031eab06904aebe29ef51ecb3c43ad8ac
fetch local.tar.gz https://codeload.github.com/SIDRePUJ/LocalBESA/tar.gz/0c89177fe7203a9bc6ee81de9673826b30e09ede b1370ae4094836bad504e0bdfc909c231777cb4e6b19963f4de962b59bac4d69
fetch gson.jar https://repo.maven.apache.org/maven2/com/google/code/gson/gson/2.13.2/gson-2.13.2.jar dd0ce1b55a3ed2080cb70f9c655850cda86c206862310009dcb5e5c95265a5e0
fetch json.jar https://repo.maven.apache.org/maven2/org/json/json/20250517/json-20250517.jar 3ea61b2a06e31edf1c91134fe9106b0ebb16628be169f3db75bc7a2b06b45796
cp cache/{gson,json}.jar lib/
tar -xzf cache/kernel.tar.gz -C "$build"
tar -xzf cache/local.tar.gz -C "$build"
find "$build"/*BESA-*/src -name '*.java' ! -path '*/test/*' > "$build/sources"
mkdir "$build/classes"
javac --release 21 -encoding UTF-8 -proc:none -cp 'lib/*' -d "$build/classes" @"$build/sources"
jar cf "$build/besa.jar" -C "$build/classes" .
mv "$build/besa.jar" bin/besa.jar
echo "BESA instalado en .deps"
