# DruckStudio für Windows bauen

## Automatisch (GitHub)

Workflow `.github/workflows/druckstudio.yml` (läuft **nicht** bei normalen Pushes):

- **Von Hand:** Actions → «DruckStudio» → Run workflow. Ohne Haken nur bauen (`DruckStudio.exe` als Artefakt zum Testen);
  mit Haken «Release anlegen» zusätzlich Release `druckstudio-X.Y.Z`.
- **Mit Tag:** `git tag druckstudio-0.1.0 && git push origin druckstudio-0.1.0` (der Tag muss zu `druckstudio/VERSION` passen).

Der Workflow testet zuerst unter Linux (`druckstudio/tests/druckstudio_test.py`), baut dann auf `windows-latest` mit
PyInstaller eine einzelne Datei `DruckStudio.exe` und hängt sie an den Release `druckstudio-X.Y.Z`.
Der Release wird **nie** als «latest» markiert (MoveEye und der Bausatz holen `releases/latest`) und ein vorhandener
Release wird nie überschrieben – für Änderungen `druckstudio/VERSION` erhöhen (Fehler: dritte Zahl +1, Funktion: zweite +1).

## Von Hand (auf dem Laptop)

```
cd druckstudio
py -m pip install pyinstaller pystray pillow
py -m PyInstaller --noconfirm --onefile --name DruckStudio --add-data "VERSION;." --hidden-import pystray._win32 druckstudio.py
dist\DruckStudio.exe --version
```

Die `.exe` zeigt ein Konsolenfenster mit der Adresse (Beenden: Fenster schliessen oder Ctrl+C) und, wenn pystray dabei
ist, ein Symbol in der Taskleiste («Öffnen», «Beenden»).

Ohne Paket geht es auch direkt: `py druckstudio.py` (nur Standardbibliothek; pystray/Pillow nur fürs Taskleisten-Symbol).
