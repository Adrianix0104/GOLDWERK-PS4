# GOLDWERK PS4 v0.2.1 – Vollbild-Korrektur (Testversion)

- Vollbildwechsel ändern nicht mehr synchron die Größe aller offenen Views. Der nächste GLib-Dispatch passt nur den dann aktiven Tab an und bündelt schnelle Wechsel.
- Beim Tabwechsel übernimmt die bereits vorhandene Aktivierungslogik die Größe des neu sichtbaren Tabs.
- Kreis und Escape verlassen jetzt auch das browserseitige Vollbild im Web-Tab. Das vorhandene Verhalten für Webseiten-Vollbild bleibt erhalten.
- CPU-Rendering und Medienprofil aus 0.2.0 bleiben unverändert. Kein neuer GPU-Treiber, keine Hardware-Videodekodierung.
- Die Title-ID GLDW00001 und das Profil /data/Goldwerk bleiben unverändert. Paketversion 00.21. Alte PKG zur Rückkehr aufbewahren. Nicht die Profildaten löschen.

## Gerätetest (PS4 Slim)
1. SHA256SUMS.txt prüfen. PKG installieren und Browser neu starten.
2. Auf einer einfachen Webseite über Options > Full screen das Browser-Vollbild ein- und mit Kreis ausschalten. Mehrmals wiederholen.
3. YouTube mit 360p öffnen und ein Video abspielen. Erst den Vollbild-Knopf im Videoplayer testen; mit Kreis zurück. Danach das Browser-Vollbild über Options getrennt testen.
4. Zwei Tabs öffnen und die Wechsel wiederholen. Auf Ton, Bild, Controller-Reaktion und die Rückkehr zur Browserleiste achten.
5. Bei erneutem Hänger merken: welche Webseite, welcher Vollbild-Knopf, vorherige Auflösung, läuft der Ton weiter und reagiert das PS-Menü noch? Nach regulärem Schließen per PS-Menü ggf. in /data/Goldwerk/logs/ui.log die Zeilen mit „GOLDWERK fullscreen viewport“ prüfen (begin/end). Nur diese Zeilen teilen; andere Logs können persönliche Daten enthalten.

Die Host-Tests kompilieren die gepatchten Vollbildfunktionen mit gemocktem GLib/WebKit und prüfen verzögerte Größenänderung, schnelle Wechsel, Tabwechsel und Wiederherstellung. Es handelt sich nicht um einen Test der echten GPU, Videoausgabe oder Firmware. Die gemeldete Ursache und Behebung des Konsolenhängers müssen noch am Gerät bestätigt werden.
