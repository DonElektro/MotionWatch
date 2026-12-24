# Stimmen der «Karte des Grossvaters»

**Freigabe:** Besitzer 23.12.2026, 21:01 («Alle sprechen», nur Deutsch), Stimmen gewählt 22:21: Hauptfigur Frau C, Mann B, Toni A, Blinki A.

- **Wer:** Erzähler, Grossvater / Vater, Lia (seit 3.73.0, unverändert) und neu die Hauptfigur (zwei Stimmen, die Rolle entscheidet),
  Toni, Blinki und die bisher stummen Sätze von Lia. Maggie bellt selbst, was in Klammern steht, bleibt stumm.
- **Dateien:** `klang/stimmen/*.ogg`, dazu je eine `.ogg.import` mit `importer="keep"` (sonst ist der Satz im fertigen Paket still),
  `stimmen.json`: «zeilen» (die ersten Stimmen), «figuren» (Stimme → Text → Datei), «muster» (Sätze mit Name, Kurs, Taste: Anfang, Ende, Datei).
- **Spiel:** `kit_abenteuer.gd` `sag()`, `stimme_datei()`, `stimme_rest()`. Der Film (`kit_regie.gd`) wartet, bis ausgesprochen ist; die nächste
  Zeile der Geschichte und Hinweise warten auch; eine Reaktion von Blinki während eines Dialogs zeigt nur den Untertitel.
- **Neuer oder geänderter Satz:** Sprechfassung in `werkzeuge/stimmen/sprechfassung.py` nachsehen, `sprechen.py` auf GitHub laufen lassen
  («Sim-Pakete», auftrag=stimmproben, ref = Zweig; spricht nur, was fehlt), Zweig `auftrag-stimmproben` holen,
  `sprechen.py --einsetzen <ordner>`, dann `liste.py` (schreibt `LISTE.md`) und `liste.py --pruefen`.
- **Test:** `werkzeuge/kit_stimmen_test.gd` (ruft auch `liste.py --pruefen` auf): ein Satz ohne Stimme macht ihn rot.
