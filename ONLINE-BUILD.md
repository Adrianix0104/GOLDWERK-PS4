# Online-Build (Entwicklung)

Die ZIP-Entwicklungsversion 0.1.0 wird hier als Quellcode-Starter weitergeführt.

## Start vom Handy
1. Öffne in GitHub **Actions** → **GOLDWERK - PS4 Toolchain Test**.
2. Tippe auf **Run workflow** (Branch main).
3. Öffne den Run und die einzelnen Schritte.

Der Test versucht das vorbereitende Patchen der exakten OrbisWeb-Version, den passenden ps4-kit-Checkout, die Installation der offenen Entwicklungswerkzeuge und den Download eines SHA-256-geprüften, älteren vorkompilierten libc++-21-Sysroots aus dem verwandten SMW-Projekt des gleichen Entwicklers. Die Kompatibilität dieses Sysroots mit dem Browser ist **experimentell**; es handelt sich nicht um das SMW-Spiel. Keine privaten Login- oder PlayStation-Daten verwenden.

Der Cross-Compiler-Test erstellt eine kleine x86-64-Objektdatei und zeigt die grundlegende Compilerfunktion, nicht einen lauffähigen Browser. Der komplette WebKit-Build ist sehr groß; ein normaler GitHub-Runner hat begrenzten SSD-Speicher. Wenn dieser Test klappt, folgt die Entscheidung über ausreichenden Build-Speicher und den eigentlichen Browser-Build. Dieser Workflow enthält **keinen automatischen PKG-Release**.

Die öffentlich einsehbaren Quellen enthalten keine Kontodaten oder Geheimnisse. Der Job verwendet minimale Repository-Leserechte.
