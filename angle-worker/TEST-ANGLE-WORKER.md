# GOLDWERK ANGLE Worker PS4 v0.1.0

Separater experimenteller Test (GLDW00005). GOLDWERK Gaming und GPU Worker GLDW00004 bleiben unverändert. Kein Browser, kein WebCore, keine Webseite, kein Spoofing. Der Test verwendet ANGLE aus denselben gepinnten, gepatchten WPE-WebKit-2.54.2-Quellen wie Gaming 0.3.1 und dieselbe Mesa/Zink/RADV-Kette wie der auf echter PS4 bestandene native Test.

1. Browser vollständig schließen.
2. Test-PKG installieren und starten. Während des Tests kann der Bildschirm schwarz sein. Ergebnis erscheint als PS4-Mitteilung; bei anhaltendem Hänger die Anwendung über PS-Menü schließen.
3. Protokoll aus `/data/GoldwerkANGLEWorker/probe.txt` schicken.

Sequenzielle 16x16-Pixeltests aus ANGLEs prefixed EGL_/GL_ entry points, ohne Mesa-Direktaufrufe für die Zeichnung: ES2/ES3 jeweils main/worker mit normalen Kontextattributen; ES2/ES3 jeweils main/worker mit WebGL-Kompatibilität, robuster Initialisierung, deaktivierten Clientarrays und impliziten Objektnamen sowie Virtualisierungsgruppe 0; erneuter main ES3. Alle GL-Fehler, Kontextfehler und letzte Schritte werden gespeichert. Die native Mesa-Anzeige wird zunächst initialisiert, ANGLE verwendet den statischen EGL-Bridge-Hook des Browsers.

Ein Erfolg zeigt nur sequentielle, eigenständige ANGLE-Kontexte in pthreads, NICHT parallele Aufrufe, WebKits externen Sharing-Kontext, WebGL im Browser oder die Funktion von vel.gg. Ein Fehler grenzt die weitere Untersuchung ein. Der Linux-Test ist lediglich ein Syntaxcheck; die Ausführung erfolgt auf PS4.
