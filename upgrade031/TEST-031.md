# GOLDWERK Gaming 0.3.1 – PS4-Test

* Gaming: GLDW00002, Version 00.31; bisherige GPU/CPU-Einstellungen bleiben im selben Profil. Kein PS4-Systemupdate.
* Decoder: GLDW00003, eigenständiger Test (kein Hardwaredecoder im Browser aktiviert).
* Erst Rückfall auf CPU bei GPU-Absturz; die vorhandenen WebGL-, Xbox-, Medien- und Vollbildtests bleiben erhalten.

## 1. Pointer Lock (echte Maus)

Gaming-Seite `orbisweb://gaming` öffnen. „Maus erfassen“ drücken. Eine USB-Maus weit über den imaginären Rand bewegen. Der Bewegungszähler und X/Y müssen sich weiter verändern; der native Browserzeiger darf während der Sperre nicht sichtbar sein. Tastatur-Escape oder Kreis/OPTIONS im Browser-Steuermodus müssen die Sperre beenden. Dann erneut erfassen, Seite neu laden und Tab wechseln. Erst danach Browser-Spiel testen. WebGL-Pixeltest erneut ausführen. Die Kamera im Spiel und die tatsächliche GPU-Leistung sind erst auf der Konsole zu beurteilen.

## 2. Werbeblocker

Options-Menü: Werbeblocker An; beim ersten Start auf die Filterkompilierung warten. Browserstatus `orbisweb://about` öffnen/aktualisieren. EasyList und EasyPrivacy müssen beide „geladen“ melden. Seite neu laden, An/Aus vergleichen und den Browser neu starten. Xbox-Werbung bleibt standardmäßig erlaubt. Der eingebaute WebKit-Filter ist kein vollständiges uBlock Origin; insbesondere Scriptlets und komplexe dynamische Regeln sind nicht garantiert.

## 3. Decoder

Decoder-Test-PKG separat installieren und starten. Ergebnisdatei nach TEST-DECODER.md auslesen. Das Ergebnis prüft nur native Symbolverfügbarkeit; tatsächliche H.264-Hardwaredekodierung erfordert einen weiteren API-/Pipeline-Test. Kein Decoder wird in Gaming zwangsweise geladen.

## 4. YouTube / Video

H.264 bevorzugen aktivieren, zunächst 240p oder 360p wählen, Seite neu laden. Video 2 Minuten laufen lassen und prüfen, ob der Puffer nachlädt. Vorhandene Auflösungs-/Codec-Hinweise und Vollbildreparatur bleiben bestehen. Die Pufferursache ist noch nicht sicher identifiziert.
