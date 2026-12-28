# Stand der Testrechner
Eine kleine Datei je Gerät (`hp.json`, `laptop.json`, `tablet.json`), geschrieben von GitHub bei Beginn und Ende eines Tests. Keine Datei = nicht eingerichtet.
`{"z": "frei" | "test" | "nebenbei", "was": Testname (höchstens 60 Zeichen), "seit": ms, "t": ms}`. «frei» heisst nur: Es läuft kein Test. Ob das Gerät an ist, steht hier nicht.
Öffentlich: nur Gerät, Zustand, Zeit und Testname. Der Zweig hat keine Abläufe und startet kein CI.
