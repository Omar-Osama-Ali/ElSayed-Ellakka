#!/bin/sh
# Usage: tools/set-domain.sh www.example.com
# Fills in the final domain in robots.txt, sitemap.xml, canonical and Open Graph tags.
[ -z "$1" ] && { echo "usage: $0 domain"; exit 1; }
D="$1"; cd "$(dirname "$0")/.."
sed -i "s/__SITE_DOMAIN__/$D/g" robots.txt sitemap.xml
sed -i "s#<!-- Canonical URL and absolute og:url / og:image are added at deployment, once the final domain is confirmed. -->#<link rel=\"canonical\" href=\"https://$D/\"><meta property=\"og:url\" content=\"https://$D/\">#" index.html
sed -i "s#content=\"assets/img/og-image.jpg\"#content=\"https://$D/assets/img/og-image.jpg\"#g" index.html
echo "Domain set to $D"
