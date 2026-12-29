# GOLDWERK Decoder Test 0.1.0 – Schritt 1

Eigenständige, kleine Test-App (GLDW00003, Version 00.10). GOLDWERK Browser und Gaming
bleiben installiert. Kein Browser, kein WebKit, keine Grafiktreiber-Kompilierung, kein
Konto, keine Netzwerkverbindung. Keine Änderung der Firmware oder vorhandener Profile.

## Auf deiner PS4 Slim
1. Erfolgreiches GitHub-Artefakt herunterladen, ZIP entpacken und SHA256SUMS.txt abgleichen.
2. GOLDWERK-Decoder-PS4-v00.10.pkg mit aktivem GoldHEN installieren.
3. GOLDWERK Decoder Test starten. Die PS4 zeigt eine Meldung mit dem Ergebnis; nach
   kurzer Wartezeit beendet sich die App. Falls sie nicht zurückkehrt, über das PS-Menü
   schließen und nicht mehrfach erzwingen.
4. Über PS4 Explorer die Datei /data/GoldwerkDecoder/probe.txt öffnen. Schicke nur das
   Ergebnis oder ein Foto der Meldung. Bei einem Abbruch steht im Log der letzte Schritt.
5. 8/8 bedeutet: die benötigten Kandidaten-Symbole sind auffindbar. Das ist noch kein
   Nachweis, dass H.264 tatsächlich decodiert wird. Fehlende Symbole oder Fehler sind
   ebenfalls verwertbare Ergebnisse. Der nächste Schritt ist erst ein separater,
   begrenzter Test mit einem selbst erzeugten H.264-Clip.

## Technische Grenzen
- Ein normaler Systemmodul-Load für VIDEODEC2 (0xCF) wird nur angefordert, wenn das
  Modul nicht bereits auffindbar ist. Nur der eigene erfolgreiche Load wird freigegeben.
- Es wird nur nach Eintrittspunkten gesucht; keine Encoder-/Decoder-Funktion wird
  aufgerufen, keine Hardware-Framebuffer reserviert. Keine Moduldateien werden ausgeliefert.
- HEVC-Symbole werden nur optional erfasst; keine Fähigkeit wird vorgetäuscht.
- Die Quellcode-/Mocktests prüfen Fehlerpfade, kein PS4-Hardwareverhalten.
- Der Test schreibt lediglich /data/GoldwerkDecoder/probe.txt, sofern verfügbar.
- Die Meldung und der Logpfad sind auf der echten Konsole noch zu testen.

Referenzen für Modul-ID, SDK-API und Kandidaten-Symbolnamen:
https://github.com/OpenOrbis/OpenOrbis-PS4-Toolchain
https://github.com/dartheniak/jaja-video-player (src/player.h, MIT; Bericht auf PS4 Pro)
https://github.com/iHaiDeeZ/ps4-kit (MIT, festgelegter Commit a4f7bfb54a08f6a217cc7129800b60078052e3ad)
Die Probe nutzt eigene Logik; keine Player-Implementierung oder Sony-Decoderbibliothek übernommen.
