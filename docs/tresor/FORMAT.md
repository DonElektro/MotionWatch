# Tresor im Digitalen Rucksack: Dateiformat und Verfahren (Fassung 1)

Programm: `quelle/639zzzzzzzzzzzzzma_tresor_kern.py` (Kern), `…mb_tresor_wege.py` (Adressen, «MoveEye sichern»), `…mc_tresor_seite.py` (Seite).
Ohne MoveEye öffnen: `werkzeuge/tresor_oeffnen.py` (braucht nur Python und das Paket `cryptography`).

## Ablage
Neben dem Rucksack: `<Datenordner>/tresor/` oder, wenn ein Laufwerk gewählt ist, `<Laufwerk>/MotionWatch/tresor/`. Dateien nur für MoveEye lesbar (0600), soweit das Laufwerk Rechte kennt.

| Datei | Inhalt | verschlüsselt |
|---|---|---|
| `tresor.json` | Nummer des Tresors, zweimal eingepackter Tresorschlüssel, scrypt-Werte | der Schlüssel ja |
| `liste.mwt` | Namen, Zeiten, Notizen, Zugänge, Papierkorb, Liste der gesicherten Einstellungen, wer geöffnet hat | ja |
| `f/<Nummer>.mwt` | eine Datei | ja |
| `stand.json` | nur Zeitpunkte: letzte Sicherung, letzte Erinnerung | nein |
| `….alt`, `….neu`, `….teil` | vorherige Fassung, gerade im Schreiben, halber Upload | wie oben |

Falsche Versuche: `<Datenordner>/tresor_versuche.json` (Benutzer, Anzahl, Zeit). Passwort und Notfall-Code zählen getrennt; ist kein Web-Passwort gesetzt, zählt der Notfall-Code je Netzwerk-Adresse (die Adresse steht dann in dieser Datei).

**Beschädigte Liste:** Dann gilt die vorherige (`liste.mwt.alt`). Das bleibt in der Liste vermerkt (`old`, Zeitpunkt): Der Tresor warnt und löscht von selbst keine Datei mehr. Dateien, die nur die verlorene Liste kannte, bleiben auf dem Laufwerk, erscheinen aber nicht mehr.

**Sichtbar für jemanden mit der Speicherkarte:** dass es einen Tresor gibt, wie viele Dateien, ungefähr wie gross, wann geändert. Nie Namen oder Inhalt.

## Schlüssel
1. **Tresorschlüssel** `MK`: 32 Byte Zufall.
2. **Eingepackt mit dem Passwort** (`pw`) und **mit dem Notfall-Code** (`nf`), je eigener Salt (32 Byte) und eigene Nonce (12 Byte):
   `KEK = scrypt(geheim, salt, n = 131072, r = 8, p = 1, 32 Byte)`, `key = AES-256-GCM(KEK, nonce, MK, AAD)`,
   `AAD = "MoveEye-Tresor/1|<id>|<pw oder nf>|<n>|<r>|<p>|<salt hex>"`.
   `geheim` ist `"pw|" + Passwort` (UTF-8, NFC) oder `"nf|" + Code` (28 Zeichen ohne Striche).
   Beim Öffnen und Einspielen werden nur Werte bis zu diesem Speicherbedarf angenommen (`128 · n · r` höchstens 128 MB, `p = 1`).
3. **Notfall-Code:** 26 Zeichen Crockford-Base32 aus Zufall (130 Bit) und 2 Prüfzeichen (die letzten 10 Bit der ersten 2 Byte von `SHA-256("MoveEye-Notfall|" + 26 Zeichen)`), in 7 Gruppen zu 4. Beim Eintippen gilt O = 0, I = L = 1, Klein- wie Grossbuchstaben.

Passwort ändern packt nur `MK` neu ein. Eine **alte Sicherungsdatei** geht weiterhin mit dem damaligen Passwort oder Notfall-Code auf.

## Verschlüsselte Datei `.mwt`
Kopf, 56 Byte: `MWT1` · Art (`L` Liste, `F` Datei) · 20 (Stückgrösse 2^20) · 2 Byte null · Nummer (16) · Salt (32, bei jedem Schreiben neu).

`K = HKDF-SHA256(MK, salt = Salt, info = "MoveEye-Tresor/1 Datei|" + id(16) + Art + Nummer(16))`, 32 Byte.

Danach Stücke zu 1 MiB Klartext, je AES-256-GCM (16 Byte Prüfwert angehängt), Verfahren STREAM:
`Nonce = 7 Byte null + Stück-Nummer (4 Byte, big endian) + 1 beim letzten Stück, sonst 0`, `AAD = Kopf + Nonce`.
Eine leere Datei hat genau ein leeres Stück. Neuer Salt = neuer Schlüssel, darum wiederholt sich nie eine Nonce. Verändern, Vertauschen, Kürzen und Anhängen fallen auf.

**Nicht erkannt wird:** wenn jemand mit Zugriff auf das Laufwerk den Ordner **oder einzelne Dateien** durch einen älteren, unversehrten Stand ersetzt:
- ältere `tresor.json`: Das damalige Passwort und der damalige Notfall-Code gelten wieder, auch wenn sie seither geändert wurden. Der Tresorschlüssel bleibt beim Ändern derselbe.
- ältere `liste.mwt`: Der damalige Stand der Einträge gilt ohne Warnung. Dateien, die erst danach dazukamen, gehören dann zu nichts und werden beim Öffnen gelöscht, wenn sie älter als ein Tag sind.
- eine Datei in `f/`: Sie wird beim Ändern nie neu geschrieben, es gibt nur eine Fassung. Eine fremde Datei oder eine andere Nummer fällt auf.

Wer ein altes Passwort **und** Zugriff auf das Laufwerk oder eine alte Sicherung hat, kommt also hinein. Dagegen hilft nur ein neuer Tresor mit neuem Passwort.

## Sicherungsdatei
Gewöhnliche `.tar` (USTAR): `tresor.json`, `liste.mwt`, `f/<Nummer>.mwt`, unverändert vom Laufwerk. Beim Einspielen wird jedes Stück jeder Datei geprüft, bevor sich etwas ändert; der bisherige Tresor bleibt als `tresor.alt-<Zeit>` liegen.

## «MoveEye sichern»
Eine Datei der Art `F` mit JSON: `settings` (= `settings_data()`), `files` (Base64), `wifi` (`ssid`, `psk`, `prio`), `version`, `t`.

**Was `settings_data()` nicht enthält und dazukommt:** Zertifikat und Schlüssel der sicheren Seite, Push-Schlüssel und angemeldete Browser, Tailscale-Zertifikat, Orte, Spielbereich, Homepage-Stand, Apple Home, GoPro-Kopplung, Claude-Profil und -Erinnerungen, Schlüssel des Claude-Programms, WLAN-Netze mit Passwort (nur NetworkManager).

**Bewusst nicht dabei:** Aufnahmen und Tagebuch, Protokolle, KI-Modelle, Karten, Touren, Rucksack-Dateien und Packlisten, Claude-Chats, Messwerte und Zähler, das Samba-Passwort (steht nur bei Samba), die Tailscale-Anmeldung, Passwörter des Betriebssystems, was nur im Browser steht (z. B. «Verstecktes im Kanal»).

Anmelde-Passwörter gibt es nur als Hash. Nach dem Zurückspielen funktionieren sie wieder, lesbar sind sie nicht.

## Grenzen
- Wer das laufende Gerät mit Systemrechten beherrscht, **während der Tresor offen ist**, kann mitlesen. Python kann den Arbeitsspeicher nicht garantiert sofort leeren.
- Was man auf ein Gerät speichert, ist dort nicht mehr verschlüsselt.
- Der Notfall-Code gilt, bis ein neuer bestätigt ist (auch nach der Benutzung). Sonst wäre man ausgesperrt, wenn das neue Papier verloren geht, bevor es gedruckt ist.
