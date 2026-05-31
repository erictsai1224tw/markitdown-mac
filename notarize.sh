#!/usr/bin/env bash
# Code-sign and notarize dist/MarkItDown.app for distribution outside the App Store.
# Run this yourself with your Apple Developer credentials. Nothing here is committed.
#
# Required environment variables:
#   DEVELOPER_ID   e.g. "Developer ID Application: Your Name (TEAMID)"
#   APPLE_ID       your Apple Developer account email
#   TEAM_ID        your 10-character Apple Developer Team ID
#   APP_PASSWORD   an app-specific password (https://appleid.apple.com)
set -euo pipefail
cd "$(dirname "$0")"

: "${DEVELOPER_ID:?Set DEVELOPER_ID to your 'Developer ID Application: ...' identity}"
: "${APPLE_ID:?Set APPLE_ID to your Apple Developer account email}"
: "${TEAM_ID:?Set TEAM_ID to your Apple Developer Team ID}"
: "${APP_PASSWORD:?Set APP_PASSWORD to an app-specific password}"

APP="dist/MarkItDown.app"
ZIP="dist/MarkItDown.zip"

if [ ! -d "$APP" ]; then
  echo "error: $APP not found. Run ./build_app.sh first." >&2
  exit 1
fi

echo "==> Signing with hardened runtime"
codesign --deep --force --options runtime --timestamp \
  --sign "$DEVELOPER_ID" "$APP"

echo "==> Zipping for notarization"
rm -f "$ZIP"
ditto -c -k --keepParent "$APP" "$ZIP"

echo "==> Submitting to Apple notary service (waits for result)"
xcrun notarytool submit "$ZIP" \
  --apple-id "$APPLE_ID" \
  --team-id "$TEAM_ID" \
  --password "$APP_PASSWORD" \
  --wait

echo "==> Stapling the notarization ticket"
xcrun stapler staple "$APP"

echo "==> Re-zipping the stapled app for upload"
rm -f "$ZIP"
ditto -c -k --keepParent "$APP" "$ZIP"

echo "Done. Upload $ZIP to your GitHub release."
