# Rückgabe Sim 3.132.0 (Zweig `wip-sim-3132-fehler`, auf `wip-sim-3131` aufgebaut)

| Punkt | Umgesetzt |
|---|---|
| Aufstell-Planer | Das Weitwinkel wird an dem Platz gerechnet, der ausprobiert wird (`_wide_at`), je Halterung (Gehäuse, Unterteil, Kopf vorne / hinten). Eigener Mast in der Szene bleibt stehen, ohne Weitwinkel zählt nur der Kopf. In hügeligem Gelände gilt die Bodenhöhe des neuen Platzes. **Wärmebild:** kommt im Planer nicht vor, nichts zu ändern |
| Prüfstand, Dämmerung | Vier Phasen (Tarnen, Velodieb, Lockmittel, Abblendlicht) beginnen bei Sonne 3° unter dem Horizont am eingestellten Datum. Alle anderen Phasen und «Ganze Nacht» unverändert. Vermerk «ab Sim 3.132.0» im Bericht und in `docs/sim_3132/DAEMMERUNG.md` (Verweis im Prüfstand-Ordner: `OFFEN.md`); im Bericht je Phase neu `sun_deg`, `hour_real` |
| Trailer | «Sieben Kapitel», die Zahl kommt aus `KAPITEL_FERTIG`; ebenso «7 Kapitel, je 15–45 Min.» im Trailer und auf der Geschichten-Karte |

**Achtung:** `DAEMMERUNG_AB` in `testrun.gd` nennt 3.132.0. Bekommt das Release eine andere Nummer, dort anpassen.

Tests: neu `planer_test.gd` (MoveEye wird für jede Halterung wirklich hingestellt und verglichen), `daemmerung_test.gd` (fünf Monate, alle Phasen); `trailer_test.gd` angepasst.
Ungeprüft: ein ganzer Prüfstand-Lauf mit MoveEye; der Trailer am Bild; romanische Zahlwörter (Korrekturlesen).

## So testest du
1. Aufstell-Planer öffnen, den Punkt von MoveEye auf der Karte verschieben: Die blaue Fläche wandert mit.
2. «Besten Platz suchen», dann «MoveEye hierhin stellen»: Die Prozente bleiben gleich.
3. «Spielen», Grossvater, «Trailer ansehen»: Es heisst «Sieben Kapitel».
