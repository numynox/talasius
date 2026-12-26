#!/bin/sh
# Writes the address and the links from the settings into the finished pages.
set -eu
url=${SITE_URL%/}
path=$(printf %s "$url" | sed -E 's#^https?://[^/]+##')
safe() { printf %s "$1" | sed -e 's/&/\&amp;/g' -e 's/"/\&quot;/g' -e 's/[\\&|]/\\&/g'; }
find /usr/share/nginx/html -type f \( -name '*.html' -o -name '*.xml' -o -name '*.json' -o -name '*.webmanifest' \) -exec sed -i \
  -e 's|https:\\/\\/site.invalid\\/__base__|https://site.invalid/__base__|g' \
  -e "s|https://site.invalid/__base__|$url|g" -e "s|/__base__|$path|g" \
  -e "s|https://link-en.invalid/|$(safe "${LINK_EN:-$url/en/}")|g" \
  -e "s|https://link-de.invalid/|$(safe "${LINK_DE:-$url/de/}")|g" \
  -e "s|https://link-it.invalid/|$(safe "${LINK_IT:-$url/it/}")|g" {} +
