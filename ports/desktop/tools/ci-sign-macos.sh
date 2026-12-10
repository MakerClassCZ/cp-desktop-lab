#!/bin/sh
# Sign the macOS packages in DIST_DIR (circuitpython-macos-*.tar.gz from ci-build.sh) with a
# Developer ID and have Apple notarize them; the packages are replaced in place.
# Usage: ports/desktop/tools/ci-sign-macos.sh DIST_DIR
# Needs MACOS_CERT_P12_BASE64 and MACOS_CERT_P12_PASSWORD (the certificate with its key);
# APPLE_ID and APPLE_APP_PASSWORD (an app-specific password) for notarization, else it is skipped.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
DIST=$(cd "$1" && pwd)
TEAM_ID=${APPLE_TEAM_ID:-EU8849Q5G3}
WORK=$(mktemp -d)
trap 'security delete-keychain "$WORK/sign.keychain-db" 2>/dev/null; rm -rf "$WORK"' EXIT

# A keychain of its own with the certificate and Apple's Developer ID intermediate.
KC=$WORK/sign.keychain-db
KC_PASS=$(openssl rand -base64 24)
security create-keychain -p "$KC_PASS" "$KC"
security set-keychain-settings -lut 3600 "$KC"
security unlock-keychain -p "$KC_PASS" "$KC"
printf '%s' "$MACOS_CERT_P12_BASE64" | base64 --decode > "$WORK/cert.p12"
security import "$WORK/cert.p12" -k "$KC" -P "$MACOS_CERT_P12_PASSWORD" -T /usr/bin/codesign > /dev/null
rm "$WORK/cert.p12"
curl -fsSL -o "$WORK/DeveloperIDG2CA.cer" https://www.apple.com/certificateauthority/DeveloperIDG2CA.cer
security import "$WORK/DeveloperIDG2CA.cer" -k "$KC" > /dev/null
security set-key-partition-list -S apple-tool:,apple: -s -k "$KC_PASS" "$KC" > /dev/null
security list-keychains -d user -s "$KC" $(security list-keychains -d user | tr -d '"')
ID=$(security find-identity -v -p codesigning "$KC" | sed -n 's/.*"\(Developer ID Application: .*\)"/\1/p' | head -1)
[ -n "$ID" ] || { echo "no Developer ID Application identity in the certificate" >&2; exit 1; }
echo "signing as $ID"

cd "$WORK"
NAMES=""
for T in "$DIST"/circuitpython-macos-*.tar.gz; do
    P=$(basename "$T" .tar.gz)
    tar xzf "$T"
    # Inside out: the libraries first, the program last. Hardened runtime, as notarization needs.
    codesign -f --timestamp -o runtime -s "$ID" "$P/libusb-1.0.0.dylib" "$P/SDL2.framework"
    codesign -f --timestamp -o runtime --entitlements "$HERE/tools/macos-entitlements.plist" -s "$ID" "$P/circuitpython"
    codesign -v --strict "$P/SDL2.framework" "$P/circuitpython"
    "$P/circuitpython" --help > /dev/null
    NAMES="$NAMES $P"
done

if [ -n "$APPLE_ID" ]; then
    # Not stapled (a bare program can't be): macOS fetches the ticket on the first start.
    # The .dSYM holds no code to run.
    zip -qry notarize.zip $NAMES -x "*.dSYM/*"
    xcrun notarytool submit notarize.zip --apple-id "$APPLE_ID" --password "$APPLE_APP_PASSWORD" \
        --team-id "$TEAM_ID" --wait --output-format json > notary.json || true
    cat notary.json
    if ! grep -q '"status" *: *"Accepted"' notary.json; then
        SUB=$(sed -n 's/.*"id" *: *"\([^"]*\)".*/\1/p' notary.json)
        [ -z "$SUB" ] || xcrun notarytool log "$SUB" --apple-id "$APPLE_ID" --password "$APPLE_APP_PASSWORD" --team-id "$TEAM_ID"
        exit 1
    fi
else
    echo "::warning::APPLE_ID not set: signed, not notarized"
fi

for P in $NAMES; do
    tar czf "$DIST/$P.tar.gz" "$P"
    ls -la "$DIST/$P.tar.gz"
done
