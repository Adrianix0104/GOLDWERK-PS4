# GOLDWERK Gaming – Medientest (00.30 und neuer)

Dieses Paket benötigt keine neue PS4-PKG. Es enthält selbst erzeugte kurze Testsignale und eine statische Diagnoseseite. Keine Fremdvideos, keine externen Dienste.

## Auf Android mit Termux (gleiches WLAN)

1. ZIP entpacken. In Termux in den entpackten Ordner mit index.html wechseln. Beispiel: `cd ~/storage/downloads/GOLDWERK-Media-Test` (tatsächlicher Ordnername kann abweichen; ggf. `termux-setup-storage` und `pkg install python`).
2. `python -m http.server 8765 --bind 0.0.0.0`
3. In Android WLAN-Einstellungen die lokale IP des Handys ablesen und in GOLDWERK öffnen: `http://IP-DES-HANDYS:8765/` (Beispiel `http://192.168.0.20:8765/`; nicht die Beispiel-IP blind übernehmen).
4. Nur im eigenen, vertrauenswürdigen WLAN betreiben; Server danach mit Strg+C stoppen. Keine Portweiterleitung.
5. H.264, VP8, VP9, MSE und HLS nacheinander anklicken; Screenshot oder Bericht zurückgeben. Tests laufen jeweils 6 Sekunden plus Pufferung.

Alternativ auf einem PC im selben WLAN Python-Server starten. Direktes Öffnen der index.html als lokale Datei kann wegen Dateiorigin-Beschränkungen den MSE/HLS-Test verfälschen; HTTP ist empfohlen.

## Einordnung

- H.264/AAC: grundlegende MP4-Wiedergabe und Ton.
- VP8/VP9/Opus: weitere häufige Codecs; keine Aussage über Leistung bei hoher Auflösung.
- MSE: schrittweise Zuführung eines fragmentierten MP4, beobachtet echten Puffer und Wiedergabe. Kein YouTube-spezifischer API-Ersatz.
- HLS: Testplaylist mit gleichen Inhalten als kleine Segmente (VOD, nicht echte Liveübertragung).
- WebRTC, WebCodecs, EME: nur Feature-Erkennung, kein Stream- oder DRM-Test.
- Alle Samples sind synthetische Bildmuster mit technischem Testton. Keine Diagnose erfordert Stream-Download oder Umgehen von Anbieterbeschränkungen.

Auf der PS4 selbst muss getestet werden: Google/YouTube und 2ix2 unterscheiden sich vom lokalen Sample, u.a. durch Netzwerk, Player-JavaScript, Server und Streamingformate. Ein bestandener lokaler Test beweist noch keine Website-Kompatibilität.
