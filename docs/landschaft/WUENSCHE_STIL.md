# Wünsche an die Stil-Bausteine (aus Kapitel 2, 4 und 5)

Gesammelt beim Bau von `schlucht_optik.gd` (24.12.2026). Die `stil_*.gd` sind dafür nicht geändert worden, die Lösungen stehen bei uns.

1. **Spiegelung des Himmels:** Zwischen hohen Wänden werden Gras, Steine, Totholz und Bach blauweiss, weil sie den offenen Himmel
   spiegeln (`SPECULAR` 0.2 bis 0.5). Wir nehmen Kopien mit 0.03 bis 0.16 (`_matt()`, `wasser_mt()`). Besser wäre ein Regler im Shader.
2. **`StilLicht.setzen`, Sonne hinter dem Berg:** Es bleibt nur das Umgebungslicht und es wird düster. Wir hellen die Farben auf (Wert `schatten`).
   Besser wäre ein eigener Wert für das Umgebungslicht im Bergschatten.
3. **Weite Sicht (Grat, Gipfel):** Ein anderer Dunst färbt die fernen Berge weiss. Kapitel 5 benutzt `StilLicht` darum nicht.
4. **`StilFels.quader`:** Die Oberseite wird uneben. Für alles, worauf man steht, braucht es eine glatte Oberseite (bei uns `_mauer()`).
5. **`StilWasser.band`:** Wo ein Bach in einen See mündet, zeichnet es ein Ufer quer durch das Wasser. Ein offenes Ende wäre gut.
