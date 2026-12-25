# GOLDWERK Browser PS4 – v0.1.0 (Entwicklungsstand)

Native PS4-Homebrew auf Basis des frei verfügbaren OrbisWeb v1.10 (WPE WebKit). Kein Android-APK, keine Windows-Emulation.
Dieses ZIP ist ein **Quellcode- und Build-Starter**, **keine installierbare PKG**. Es lädt den Originalquellbaum erst auf deinem Linux-Rechner herunter, prüft dessen Git-Commit-ID, passt ihn lokal an und bereitet die Build-Schritte vor.

## Neuerungen im Patch
- Paketname GOLDWERK Browser, eigenständige Title-ID GLDW00001; Paketversion 00.10, erwarteter Dateiname GOLDWERK-PS4-v00.10.pkg.
- Eigene Startseite in Deutsch und Schwarz/Gold, Xbox Cloud Gaming, YouTube, DuckDuckGo und Wikipedia als Schnellzugriffe.
- Eigenes Symbol und eigener Startbildschirm; Browser-About mit GOLDWERK und Erhalt der OrbisWeb-Credits.
- Browserdaten in /data/Goldwerk statt /data/Wisp (App-Quellen und Fontcache angepasst).
- DuckDuckGo als Standardsuche, Passwort-Speicherangebot standardmäßig aus. Vorhandener Adblocker bleibt standardmäßig aus; YouTube-Adskip-Einstellung ebenfalls aus.
- Native Engine, Controller, Tabverwaltung, Dateiverwaltung etc. vom Original; nicht neu implementiert. Keine Garantie für beliebige Firefox-Erweiterungen, insbesondere uBlock Origin.

## Schritt 1 – am Ubuntu-Laptop
ZIP entpacken, Terminal im entpackten Ordner öffnen:

    bash build.sh doctor

Das zeigt Werkzeuge, Speicher und SDK-Stand an. Der Check installiert nichts. Ubuntu x86_64 (oder WSL), viel freier Speicher (60 GiB als **grobe** Mindestempfehlung, ggf. deutlich mehr), stabile Internetverbindung und ausreichend RAM sind empfehlenswert. Die HP-EliteBook-Hardware könnte beim WebKit-Build sehr lange brauchen. Der Script-Standard nutzt nur zwei parallele Compiler-Jobs; bei knappen Ressourcen WISP_JOBS=1.

Git, Python 3 und Pillow werden schon zum Vorbereiten benötigt. Falls fehlend:

    sudo apt update
    sudo apt install git python3 python3-pil unzip

    bash build.sh prepare

Damit wird ~/goldwerk-ps4/OrbisWeb angelegt. Eine bereits vorhandene Kopie wird nicht überschrieben. Bei einem abgebrochenen Download oder Patch bitte die Fehlermeldung überprüfen, statt das Verzeichnis blind zu löschen.

## Schritt 2 – PS4-Kit einrichten
Der Upstream-Build erfordert ps4-kit, OpenOrbis-SDK, libc++ 21, clang/LLVM 21, und einen passenden bereits aufgebauten Sysroot. Nur Standard-gcc reicht nicht. Die Installation und Erstellung der Toolchain richtet sich nach der Upstream-Anleitung; nicht automatisch im Starter, da sie je nach Ubuntu-Version und vorhandenen SDK-Dateien variiert.

    bash build.sh kit-source

Diese Funktion versucht, die exakt geforderte ps4-kit-Revision zu laden und den OrbisWeb-Toolchain-Patch anzuwenden. Falls die Revision öffentlich nicht verfügbar ist, bricht sie ab; keine Ersatzversion wird erraten. Installationsanleitung: https://github.com/iHaiDeeZ/ps4-kit und die README.md in ~/goldwerk-ps4/ps4-kit. SDK und Sysroot sind unabhängig vom Quellen-Checkout einzurichten. Danach:

    bash build.sh doctor

OrbisWeb-Anleitung nach prepare: ~/goldwerk-ps4/OrbisWeb/docs/BUILDING.md.
Paketbau erst starten, sobald der Check erfolgreich ist. Existierende ~/wisp-, ~/ps4-kit- oder fremde ~/wisp-build-Pfade werden nicht überschrieben. Der Upstream verwendet diese Namen selbst; relevante Tools können weitere Voraussetzungen haben.

## Schritt 3 – bauen (erst mit vollständiger Toolchain)

    bash build.sh build

Der Build ruft OrbisWeb-Skripte für Cross-Compiler-Konfiguration, Schriftarten, Bibliotheken, Medien, Mesa, Dawn, WebKit (inkl. JIT) und Packaging auf. Benötigt viele Downloads und möglicherweise Stunden. Download-/Archivmanager-Bibliotheken sind optional im Upstream und in diesem Starter nicht separat gebaut. Keine UnRAR-Lizenzoption. Nach Erfolg sollte die Datei an diesem Ort liegen:

    ~/goldwerk-ps4/OrbisWeb/out/GOLDWERK-PS4-v00.10.pkg

Der Starter prüft den PKG-Magic-Header und schreibt die SHA-256-Prüfsumme. Eine Headerprüfung ist keine Signatur-, Funktions- oder Geräteprüfung. Erst nach echter Kompilierung entsteht die PKG. Nicht einfach dieses ZIP umbenennen.

## Schritt 4 – später auf der PS4 testen
PS4 Slim mit bereits vorhandenem GoldHEN (dein Setup: FW 14.00, laut deiner Angabe).
Eine tatsächlich gebaute PKG per geeigneter USB / GoldHEN Package Installer installieren. Original OrbisWeb installiert lassen, damit ein A/B-Vergleich möglich bleibt. Die eigene Title-ID soll ein Überschreiben des Originalpakets verhindern; auf der Konsole noch nicht getestet. Kein Firmwareupdate erforderlich für diesen Projektentwurf, tatsächliche Kompatibilität unbekannt.

Prüfplan:
1. App erscheint als GOLDWERK Browser, startet und kehrt sauber zum PS4-Menü zurück.
2. Startseite, Links, Suche, Controller, Vollbild und Menü funktionieren.
3. YouTube mit 360p/720p jeweils mehrere Minuten testen; RAM und Pool beobachten. Abstürze protokollieren.
4. Xbox Cloud: erst Startseite und UI, dann Login in autorisiertem eigenem Konto, dann eine kleine Spielsession mit regulärer Werbung. Keine Zugangsdaten an den Entwickler senden. Bei Stream- oder Werbeproblemen mit deaktiviertem Adblocker testen; kein Werbe- oder Zugangs-Bypass.
5. Cloud-Gaming ist **offen**: OrbisWeb setzt im Build USE_GSTREAMER_WEBRTC=OFF. Streaming-Kompatibilität/Video- und Input-Pipeline bedürfen gesonderter Prüfung. Die Änderungen an der Oberfläche beheben keinen bekannten Speicher- oder Stream-Absturz automatisch.
6. Überprüfen, ob /data/Goldwerk unabhängig von /data/Wisp befüllt wird. Originaldaten nicht löschen.
7. Internet-Sicherheit: vor echten Logins Sicherheitsstand von Engine/TLS/Erweiterungen prüfen. Testsoftware für private Testumgebung; nicht als sicherheitsgeprüften Alltagsbrowser verwenden.

## Stand der Prüfung
- Patch auf sechs echten Upstream-Dateien aus v1.10 angewendet.
- Bash-Syntax, Python-Syntax und lokale Patch-Anker geprüft. Kein vollständiger Checkout oder SDK-Build in dieser Entwicklungsumgebung.
- Hardwaretests und Performance-Optimierung ausstehend; keine fertige PKG.
- Die Build-Anleitung basiert auf dem Upstream, ist nicht end-to-end mit der kompletten Toolchain validiert.

## Herkunft / Lizenz
OrbisWeb von iHaiDeeZ: https://github.com/iHaiDeeZ/OrbisWeb/tree/v1.10
Git-Commit des Versionsstands: fe99bc0cc7aa9cd86466762413559357101c5888
ps4-kit: https://github.com/iHaiDeeZ/ps4-kit ; geforderter Commit a4f7bfb54a08f6a217cc7129800b60078052e3ad.
OrbisWeb ist GPL-2.0-or-later, siehe beigefügtes LICENSE-OrbisWeb und Upstream-Credits. Diese GOLDWERK-Quellcodeänderungen werden unter denselben Bedingungen angeboten. Einzelne Engineteile besitzen eigene Lizenzen. Bei Weitergabe einer kompilierten Version zugehörigen vollständigen Quellcode, eigene Änderungen, Buildanweisungen und relevante Lizenzen entsprechend den jeweiligen Lizenzen bereitstellen. GOLDWERK ist inoffizieller Homebrew und steht in keiner Verbindung zu Sony, Microsoft oder YouTube.
