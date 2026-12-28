# GOLDWERK Gaming 0.3.0 – experimenteller PS4-Grafiktest

## Was diese Testversion enthält
- Eigenes Paket: Title-ID GLDW00002, Version 00.30, Name GOLDWERK Gaming; eigenes Browserprofil /data/GoldwerkGaming. GOLDWERK Browser (GLDW00001, /data/Goldwerk) bleibt separat installiert. Das ist kein Update über die Browser-PKG.
- WPE WebKit 2.54.2, Mesa 26.0.8 mit PS4-Kit-Patches, allgemeinem Zink-Port und statischem EGL. ANGLE WebGL 1/2 im JIT-Webprozess; CPU- und GPU-Prozess werden beide gepackt. Der Browser benutzt weiterhin WebKit, nicht Chrome/Chromium.
- CPU ist beim ersten Start bewusst voreingestellt. CPU + GPU (Hybrid, empfohlen für den ersten Test) und volle GPU-Zeichnung sind über Einstellungen wählbar. Nach einem uncleanen Ende mit GPU (auch nach Schließen im PS-Menü) startet der Browser bewusst in CPU-Sicherheit auf der Gaming-Seite. Nach einem regulären Neustart im Browser bleibt die gewählte Kombination erhalten. Die vorhandene automatische CPU-Rückfalllogik bei wiederholten Webprozess-Abstürzen bleibt erhalten.
- Desktop-Kompatibilitätsprofil Chrome (Windows) standardmäßig in dieser separaten Test-App; Safari (Mac) und andere Browserkennungen bleiben wählbar. Es ist nur ein Kompatibilitätsprofil, keine andere Engine.
- Options > GOLDWERK Gaming oder Startseiten-Link: Spiellinks, echter WebGL-1/2-Kontext- und Pixeltest, Anzeige von Renderer und verfügbarer API. Diagnose läuft nur auf Knopfdruck, ohne Datenversand. Es werden keine Fähigkeiten vorgetäuscht.
- Vorhandene native Maus-/Tastatur- und Gamepad-Unterstützung, CPU-Videoqualität und der v0.2.1-Vollbildpatch bleiben enthalten.

## Xbox-Werbung und Werbeblocker
- Options > Werbeblocker zeigt An/Aus und schaltet den integrierten EasyList/EasyPrivacy-Blocker für alle Seiten um. Der Schalter lädt eine laufende Cloud-Session nicht zwangsweise neu.
- Einstellungen > Privacy > Xbox-Werbung zulassen ist standardmäßig aktiv. Der integrierte Blocker bleibt auf HTTPS Xbox.com und Subdomains aus, auch wenn global eingeschaltet. Die Ausnahme kann ausgeschaltet werden. Separate Erweiterungen müssen bei Bedarf manuell ausgestellt werden.
- Im Xbox-Test vor dem Start des Spiels Werbeblocker ausschalten bzw. Xbox-Ausnahme aktiv lassen; normale Werbevideos abspielen lassen. Kein Umgehen der Werbung oder Zeitlimits. Autoplay in den Browser-Einstellungen auf Allow und Desktop-Modus prüfen.
- Wenn das Fortnite-Startbild animiert hineinzoomt und verschwindet, ist das kein Nachweis eines Browser-Zoomfehlers. Danach kann die Werbung oder der Stream scheitern; die Ursache ist noch offen.
- Optional unter Diagnostics Xbox-Werbeplayer messen und Page messages in the log aktivieren, Xbox-Tab schließen und neu öffnen. Nur Zeilen [GOLDWERK Xbox media] aus /data/GoldwerkGaming/logs/web.log teilen. Ereignisname, Medienart, ready/network state und Fehlercode werden ohne URL oder persönliche Daten protokolliert; höchstens 40 Ereignisse pro Xbox-Frame. Drittanbieter-Frames werden nicht instrumentiert.
- WebRTC und EME sind nicht in diesem Engine-Build enthalten; weder das Öffnen des Werbeplayers noch der Cloud-Stream können garantiert werden. Hardware-Videodekodierung bleibt eine eigene Entwicklung.

## Installation und erste Tests auf der PS4 Slim
1. Erst eine erfolgreich gebaute PKG herunterladen; SHA256SUMS.txt prüfen. GOLDWERK-Gaming-PS4-v00.30.pkg installieren, die stabile GOLDWERK Browser-App nicht löschen. Alte PKG aufbewahren. Nicht /data/Goldwerk oder /data/GoldwerkGaming löschen.
2. Beim ersten Start ist CPU gewählt. Options > GOLDWERK Gaming öffnen, WebGL-Test im CPU-Modus ausführen. Kein WebGL-Kontext ist hier erwartbar.
3. Options > Settings, Drawing and memory > Drawing = CPU + GPU; WebGL 1 and 2 = On. Den angebotenen Neustart regulär im Browser durchführen. Gaming-Seite öffnen und WebGL-Test starten. Erwartung erst jetzt: beide Kontexte und Pixeltest erfolgreich. Renderer kann von WebKit anonymisiert sein.
4. Eine einfache Seite und dann das bekannte Five testen. Browserprofil Chrome (Windows), mobile Ansicht aus. Mit angeschlossener Maus und Tastatur beginnen. Erst nach stabilem Fenstermodus Vollbild ausprobieren. Controller-Funktionen bei Bedarf testen.
5. Nur wenn Hybrid stabil ist, volle GPU-Zeichnung unter Drawing ausprobieren. Bei Freeze regulär über das PS-Menü schließen; beim nächsten Start greift der CPU-Sicherheitsstart. Wenn es wiederholt hängt, stabile Browser-App nutzen und Gaming-App in CPU belassen.
6. Bei Problemen nur relevante Zeilen aus /data/GoldwerkGaming/logs/ui.log und web.log mitteilen; keine Cookies, Kontodaten oder vollständige Logs teilen. Welche Seite, welcher Rendering-Modus, WebGL-Test und Ton/Bild/PS-Menü-Reaktion?

## Offene Arbeiten
- GPU-Patches wurden separat auf Quellkompatibilität geprüft. Der Gaming-Build kompiliert zuerst die Mesa-Archive und danach WebKit/ANGLE; ein erfolgreicher Link und PKG-Header bedeuten noch keine verifizierte GPU-Laufzeit auf der Slim.
- WebGPU/Dawn ist absichtlich deaktiviert, um zunächst WebGL 1/2 zu validieren.
- GStreamer/FFmpeg decodieren weiterhin per CPU; Hardware-Videodekodierung und WebRTC sind **nicht** enthalten. Cloud-Gaming-Links sind nur Schnellzugriffe, Fortnite über Xbox Cloud bzw. GeForce NOW ist damit noch nicht bestätigt bzw. wegen fehlender WebRTC-Unterstützung nicht zu erwarten.
- Five kann zusätzliche, nicht unterstützte Browser-APIs benötigen. Keine Behauptung, dass ein Desktop-Browserprofil oder der Grafiktest Five garantiert spielbar macht.
- Quellen und Lizenz siehe Repository und OrbisWeb 1.10 (GPL-2.0-or-later). Libdrm 2.4.125 (nur Header) wird aus dem veröffentlichten Release bezogen, SHA256 d4bae92797a50f81a93524762e0410a49cd84cfa0f997795bc0172ac8fb1d96a; siehe Freedesktop-Release-Mitteilung und Yocto-Paketupdate.

Die Host-Tests sind Mock-Tests, keine Konsolenemulation. Die PS4-GPU wird erst von dir mit dem lokalen Grafiktest geprüft.
