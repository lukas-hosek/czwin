#!/bin/sh
# Build dist/czwin-layout_<version>_all.deb
set -e
cd "$(dirname "$0")"
version=$(sed -n 's/^Version: //p' debian/control)
root=$(mktemp -d); trap 'rm -rf "$root"' EXIT
chmod 755 "$root"
install -Dm644 src/symbols/czwin   "$root/usr/share/X11/xkb/symbols/czwin"
install -Dm644 src/czwin.xml       "$root/usr/share/ibus/component/czwin.xml"
install -Dm755 src/czwin-engine    "$root/usr/libexec/czwin-engine"
install -Dm755 src/czwin-register  "$root/usr/libexec/czwin-register"
install -Dm644 README.md           "$root/usr/share/doc/czwin-layout/README.md"
install -Dm644 LICENSE             "$root/usr/share/doc/czwin-layout/copyright"
install -Dm644 debian/control      "$root/DEBIAN/control"
install -Dm644 debian/triggers     "$root/DEBIAN/triggers"
install -m755 debian/postinst debian/prerm "$root/DEBIAN/"
mkdir -p dist
dpkg-deb --root-owner-group --build "$root" "dist/czwin-layout_${version}_all.deb"
