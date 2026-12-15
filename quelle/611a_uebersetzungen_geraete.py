#@ MoveEye – Teil 611a: Texte der Geräteliste (Vertrauenswürdige Geräte: umbenennen, zusammenfassen, Filter, alte Geräte) und der Fernzugriff-Meldung am Pi – Deutsch, Französisch, Italienisch, Romanisch. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rechte, web
#@ Einstieg: _HX_GERAETE (hx_register), WEB_PAGE (/*TRUSTDE*/ = deutsche Texte der Karte, Teil 530 trustLoad)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/fernzugriff_geraete_test.py
#@ Entscheide: Besitzer 15.12.2026 08:07 (Teil 042); 4.97.1: «pro Benutzer + Geräteart EINE Karte … – alle zusammenfassen?» (Besitzer 15.12.2026, Codewort 17:39–17:40)
# Stil wie 611 / 639zzm: fr / it per Du, rm Rumantsch Grischun (apparat, utilisader). Von Muttersprachlern noch zu prüfen.
_HX_GERAETE = {
    "All users": ("Alle Benutzer", "Tous les utilisateurs", "Tutti gli utenti", "Tut ils utilisaders"),
    "All devices": ("Alle Geräte", "Tous les appareils", "Tutti i dispositivi", "Tut ils apparats"),
    "Filter by user": ("Nach Benutzer filtern", "Filtrer par utilisateur", "Filtrare per utente", "Filtrar tenor utilisader"),
    "Filter by device": ("Nach Gerät filtern", "Filtrer par appareil", "Filtrare per dispositivo", "Filtrar tenor apparat"),
    "Same device?": ("Dasselbe Gerät?", "Le même appareil ?", "Lo stesso dispositivo?", "Il medem apparat?"),
    "same user and same kind of device": ("gleicher Benutzer und gleiche Geräteart", "même utilisateur et même type d’appareil",
                                          "stesso utente e stesso tipo di dispositivo", "medem utilisader e medema sort d’apparat"),
    "same address and same kind of device": ("gleiche Adresse und gleiche Geräteart", "même adresse et même type d’appareil",
                                             "stesso indirizzo e stesso tipo di dispositivo", "medema adressa e medema sort d’apparat"),
    "merge all?": ("alle zusammenfassen?", "tout regrouper ?", "unire tutti?", "unir tut?"),   # 4.97.1: one card per user + kind of device
    "Merge": ("Zusammenfassen", "Regrouper", "Unire", "Unir"),
    "Merge these entries into one device? Nobody is logged out, nothing is deleted.": (
        "Diese Einträge zu einem Gerät zusammenfassen? Niemand wird abgemeldet, nichts wird gelöscht.",
        "Regrouper ces entrées en un seul appareil ? Personne n’est déconnecté, rien n’est supprimé.",
        "Unire queste voci in un solo dispositivo? Nessuno viene disconnesso, niente viene cancellato.",
        "Unir questas inscripziuns ad in apparat? Nagin na vegn deconnectà, nagut na vegn stizzà."),
    "No, different devices": ("Nein, verschiedene Geräte", "Non, appareils différents", "No, dispositivi diversi", "Na, apparats differents"),
    "Rename": ("Umbenennen", "Renommer", "Rinomina", "Renumnar"),
    "Device name": ("Gerätename", "Nom de l’appareil", "Nome del dispositivo", "Num da l’apparat"),
    "not used for over 30 days": ("über 30 Tage nicht benutzt", "pas utilisé depuis plus de 30 jours", "non usato da più di 30 giorni",
                                  "betg duvrà dapi passa 30 dis"),
    "Separate again": ("Wieder trennen", "Séparer à nouveau", "Separare di nuovo", "Separar puspè"),
    "Programs on the Pi itself (no message)": ("Programme am Pi selbst (keine Meldung)", "Programmes sur le Pi lui-même (pas de message)",
                                               "Programmi sul Pi stesso (nessun messaggio)", "Programs sin il Pi sez (nagin messadi)"),
    "On the Pi itself": ("Am Pi selbst", "Sur le Pi lui-même", "Sul Pi stesso", "Sin il Pi sez"),
    "on the Pi": ("am Pi", "sur le Pi", "sul Pi", "sin il Pi"),
    "please confirm": ("bitte bestätigen", "merci de confirmer", "conferma per favore", "per plaschair confermar"),
    "unknown action": ("unbekannte Aktion", "action inconnue", "azione sconosciuta", "acziun nunenconuschenta"),
}
hx_register(_HX_GERAETE)
WEB_PAGE = WEB_PAGE.replace("/*TRUSTDE*/{}", json.dumps({_k: DE.get(_k, _v[0]) for _k, _v in _HX_GERAETE.items()}, ensure_ascii=False), 1)
