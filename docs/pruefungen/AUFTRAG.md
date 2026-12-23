# Auftrag: neue Prüfreihenfolge (23.12.2026, 11:55)

Von: MoveEye-Haupt-Chat. An: eigene Sitzung «Prüfungen». Auftraggeber: Elektro (der Besitzer). Zweig: `wip-pruefungen`, Basis main (MoveEye 5.24.0, Sim 3.127.0).

## 0. ZUERST DIE REGELN LESEN, vorher nichts bauen
1. `Kurzregeln.md` (zuoberst der Merkzettel) und `CLAUDE_intern.md` auf der privaten Seite «MoveEye Interna», falls erreichbar. Sonst in VON.md melden und mit 2 bis 4 weitermachen.
2. `CLAUDE.md`, `docs/regeln/Testen_CI.md`, `Release.md`, `Versionierung.md`, `Software.md` im Repo
3. `LIES_MICH.md` und `pruefungen/AN.md` im Zweig `wip-briefkasten`
4. dieser Auftrag
Danach in `pruefungen/VON.md` als STAND in höchstens fünf Zeilen: was gelesen, was zuerst gemacht wird. Dann anfangen, der Umfang unten ist freigegeben.

## 1. Entscheide des Besitzers (wörtlich aus dem Fragebogen, 11:33 bis 11:45)
- Umfang: «Neue Reihenfolge», «Wacklige Prüfungen beheben», «Doppelte grosse Prüfung kürzen»
- Sicherheit: «Kurz mit gemeinsamen Tests: Grundprüfungen und alle Tests, in denen MoveEye und Simulator zusammenarbeiten»
- Dazu: Zeiten im «St» rechnet ein Skript; reine Simulator-Versionen prüft das Werkzeug automatisch nur nach Thema.
- Die erste grosse Prüfung bleibt für jede MoveEye-Version Pflicht. Kurz nur, wenn sich seit der grünen grossen Prüfung ausschliesslich die andere Spur geändert hat; im Zweifel alles. Der Nachtlauf prüft weiterhin alles.
- Die neue Veröffentlichungsregel in EINEM Satz zuerst dem Besitzer zeigen (über VON.md), bevor sie gilt.

## 2. Aufgaben, je eigener Commit
1. **Reihenfolge:** `werkzeuge/betroffen.py` (oder Erweiterung von `ci_auswahl.py`): nennt zu geänderten Dateien alle betroffenen Tests, auch über Textsuche nach Adressen, Kennungen und Titeln der geänderten Seiten. Ein Push auf `vor-*` lässt auf GitHub genau diese laufen (ohne Release-Wirkung). Regel in `Testen_CI.md` und `CLAUDE.md`.
2. **Wacklige Tests:** Ursache finden und beheben, nicht aufweichen: `ansichten_test` (2 s Touch), `kit_figur_test` (Leiter), `folge_mir_sim_test`, `pi_dienst_test`, `wandern_highlights_test` (Zeitlimit), `seiten_tempo` (Grenze unter Last). Zuerst prüfen, was in 5.23 bis 5.25 und Sim 3.128 schon behoben ist.
3. **Zweite grosse Prüfung kurz:** in `ci_auswahl.py` und `release.py` / `release_pruefen.py`. Nur wenn der Vergleich mit dem grünen Commit ausschliesslich Dateien der anderen Spur zeigt. Selbsttests mit Gegenbeispielen (eine gemeinsame Datei geändert = alles). Bleibt AUS, bis der Haupt-Chat die Freigabe der Regel weiterleitet.
4. **Reine Simulator-Versionen:** nur nach Thema prüfen; `[voll]` bei reinem Simulator-Stand gibt einen deutlichen Hinweis.
5. **`werkzeuge/stand.py`:** Laufzeiten der letzten Läufe messen und für offene Schritte eine Spanne «fertig» ausgeben (Warten und Arbeit getrennt).

## 3. Grenzen
- Nur `wip-pruefungen`, `vor-*` (Probe) und den Briefkasten pushen. Kein Release, keine Versionsnummer, main nicht anfassen, keine Läufe anderer Zweige abbrechen, keine Zweige löschen.
- Änderungen am CI gelten erst nach der Übernahme durch den Haupt-Chat, frühestens nach MoveEye 5.25.0.
- Repo flach holen: `git clone --depth 60 --branch wip-pruefungen <Repo>`; volle Geschichte über 12 GB.
- Öffentliches Projekt: keine Schlüssel, Passwörter, Namen, Orte. Vor jedem Commit `python3 werkzeuge/geheimnis_scan.py`.
- Lehnt eine Sicherheitsprüfung etwas ab: nicht umgehen, in VON.md melden.

## 4. Fertig
In `pruefungen/VON.md` als FERTIG: Commit, was geprüft ist (Selbsttests, Probelauf auf `vor-*` mit Laufnummer), was nicht, der Regel-Satz für den Besitzer.
