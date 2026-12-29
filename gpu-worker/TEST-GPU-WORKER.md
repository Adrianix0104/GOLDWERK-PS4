# GOLDWERK GPU Worker PS4 v0.1.0

Separater, experimenteller nativer Test (GLDW00004). Er verändert weder GOLDWERK Gaming noch Firmware-Einstellungen. Kein WebKit, ANGLE, Video, Browser oder Netzwerkcode im Testprogramm. Verwendet dieselbe Mesa/Zink/RADV-Kette wie Gaming 0.3.1, aber in einem eigenen Prozess. Die Treiberbibliotheken stammen aus dem vorhandenen gepinnten Build.

1. GOLDWERK Gaming vollständig schließen (OPTIONS > Anwendung schließen).
2. Test-PKG separat installieren und starten. Nach Abschluss erscheint eine PS4-Mitteilung; das Programm beendet sich. Ein schwarzer Bildschirm während der Berechnung ist normal. Bei anhaltendem Hänger die Anwendung per PS-Menü schließen; nicht wiederholt starten.
3. Mit PS4 Explorer oder FTP `/data/GoldwerkGPUWorker/probe.txt` öffnen und das Protokoll schicken. Jeder GPU-Schritt wird vor dem Aufruf protokolliert, auch wenn der Treiber danach hängt.

Fünf sequenzielle 16x16-Pixeltests: Hauptthread ES2/ES3, neuer pthread ES2/ES3, Hauptthread ES3 erneut. Jeder erstellt einen eigenen EGL-Kontext und Pbuffer, entfernt die Bindung und gibt den Kontext frei. Das ist ein echter GL-Clear/Readback-Test, kein Shaderbenchmark. `PASS` erfordert passende RGBA-Werte und GL_NO_ERROR. Eine ES2-Anforderung kann einen neueren ES-Kontext liefern; die tatsächlich gemeldete Version steht im Log.

- 5/5: nativer Treiber erlaubt diese Thread-Operationen. Als nächstes ANGLE/WebKit untersuchen; kein Nachweis, dass vel.gg funktioniert.
- Hauptthread erfolgreich, Worker nicht: Problem auf nativer Treiber-/Thread-Ebene eingrenzen.
- Schon Hauptthread fehlgeschlagen: standalone Initialisierung oder Treiber prüfen; kein Rückschluss auf WebKit-Worker.
- Software-Hosttest dient nur zur Prüfung der Testlogik. PS4-Hardwaretest bleibt offen.
