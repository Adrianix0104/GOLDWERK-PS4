# GOLDWERK PS4 v0.2.0 – CPU-Media-Test

## Änderungen
- YouTube-Qualitätsvorgabe: 360p, zusätzlich 144p und 240p wählbar.
- H.264 bleibt bevorzugt. Korrekte Auswertung auch bei MIME-Parametern mit Anführungszeichen, Leerzeichen, Dezimal- und Bruchwerten.
- Auch ohne MediaSource werden vorhandene native Fähigkeiten nur eingeschränkt, nicht vorgetäuscht. Webseiten können die Qualitätsvorgabe ignorieren.
- Startseiten-Link auf die mobile YouTube-Seite, die eventuell leichter läuft. Normale YouTube-Adresse bleibt im Adressfeld verfügbar.
- Optionale Messwerte der Video-Frames, Bildaussetzer, Puffer, Wiedergabefortschritt und Warteereignisse. Reine Messung, keine behauptete Verbesserung der A/V-Synchronisation.
- Keine GPU- oder Hardware-Videodekodierung und kein WebRTC in dieser CPU-Version. Xbox Cloud Gaming ist nicht bestätigt.

## Test auf der PS4
1. SHA256SUMS.txt prüfen. PKG installieren (gleiche Title-ID GLDW00001; bestehende Einstellungen bleiben in /data/Goldwerk). Alte PKG zur Rückkehr aufbewahren. Nicht die Profildaten löschen.
2. Andere Tabs schließen, Browser neu starten. Einstellungen > Pages and JavaScript > YouTube-Videoqualität auf 360p setzen und H.264 bevorzugen einschalten. Eine vorher ausdrücklich gesetzte Qualitätsvorgabe bleibt bestehen.
3. YouTube öffnen; in der Videoqualität manuell 360p wählen, falls YouTube die Vorgabe ignoriert. In der Video-Statistik (Stats for nerds) Codec, Auflösung, Dropped Frames und Buffer Health prüfen.
4. Je 60 Sekunden 144p, 240p, 360p und 480p testen; zunächst ohne Vollbild. Auf Bild, Ton und RAM-Anzeige achten.
5. Optional unter Diagnostics sowohl YouTube-Wiedergabe messen als auch Page messages in the log aktivieren, Tab schließen und YouTube neu öffnen. Nach etwa 60 Sekunden Wiedergabe /data/Goldwerk/logs/web.log abrufen. Nur die Zeilen mit [GOLDWERK video] weitergeben; andere Logzeilen können persönliche Daten enthalten. Danach beide Protokolloptionen wieder deaktivieren.

Die Messwerte erfassen pro zehn Sekunden die Änderung der Video-Frames, verworfene Frames, Wiedergabefortschritt und Puffer. Ein voller Puffer bei vielen verworfenen Frames spricht eher für Dekodier-/Darstellungslast, ein leerer Puffer eher für Datenversorgung. Das ist noch keine eindeutige Diagnose.

Der Build basiert auf OrbisWeb 1.10 (GPL-2.0-or-later) und der bisherigen CPU-Konfiguration. Quellen und Lizenzen siehe Repository. Tests im Build prüfen JS-Logik und PKG-Header, nicht die tatsächliche PS4-Performance.
