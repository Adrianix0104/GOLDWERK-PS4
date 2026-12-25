# GOLDWERK PS4 v0.1.0 – CPU-Test

Inoffizieller Homebrew-Browser auf Basis von OrbisWeb 1.10 (GPL-2.0-or-later), WPE WebKit 2.54.2. Kein Sony- oder Microsoft-Produkt.

## Testumfang
- Separate Title-ID GLDW00001, Profile in /data/Goldwerk, eigenes Logo und Startseite.
- CPU-Zeichnung, JIT/WebAssembly, GStreamer/FFmpeg-Medien, Browserfunktionen des Upstreams.
- GPU-Zeichnung, WebGL, WebGPU in dieser Testversion absichtlich nicht enthalten. Die GPU-spezifischen Upstream-Mesa-Quellen sind noch nicht vollständig vorbereitet.
- Xbox Cloud Gaming ist nicht garantiert: Der Upstream deaktiviert GStreamer-WebRTC und MediaStream. Die WebRTC/Streaming-Pipeline wird in diesem Build nicht neu implementiert.
- Kein Hardware-, Dauer-, Sicherheits- oder Streamingtest bislang.

## Installation und erste Prüfung
1. ZIP aus GitHub Actions entpacken. Nur GOLDWERK-PS4-v00.10.pkg installieren, nicht das ZIP.
2. SHA-256 mit SHA256SUMS.txt abgleichen. PKG-Header-Test und Hash ersetzen keine Funktionsprüfung.
3. Auf der PS4 mit bereits aktivem GoldHEN im Package Installer installieren. Original OrbisWeb nicht löschen.
4. App öffnen, Startseite, Steuerung, Internet, dann YouTube-Video mit niedriger Auflösung testen. Private Konten erst nach Sicherheitsprüfung verwenden.
5. Wenn es abstürzt, Bildschirmfoto und ggf. /data/Goldwerk/logs bereitstellen (keine Zugangsdaten veröffentlichen).
6. Xbox Cloud Gaming zunächst nur Startseite testen; keine Erfolgsgarantie.

## Quellen
https://github.com/Adrianix0104/GOLDWERK-PS4 – dazu gehört die erzeugte Patch-Datei in diesem Artifact und die exakten Upstream-Stände in den Build-Skripten. Bei einer Weitergabe der Binärdatei sind die vollständigen korrespondierenden Quellen und Lizenzen der eingebundenen Komponenten gemäß den jeweiligen Lizenzbedingungen bereitzustellen. Originalentwickler iHaiDeeZ und WebKit-/Bibliotheksautoren behalten ihre Credits.