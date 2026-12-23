#@ MoveEye – Teil 639zzzzzzh: Ansicht «Höhe» auf der Karte (/karte) – farbige Höhenlinien («Linien») oder eingefärbtes Gelände («Fläche») mit einer Farbskala, die sich dem sichtbaren Gelände anpasst, genaue Höhe beim Antippen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: karte, programm
#@ Einstieg: HOEHE_JS (window.KQ: pref / setPref "hoehe", hoeheArt / setHoeheArt "linien" | "flaeche", hoeheDa, hoeheAt, hoeheStil, hoeheMap), _pf_639zzzzzzh (PAGE_FILTERS)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/karte_hoehe_test.py, hoehe_selftest
#@ Entscheide: Ansicht «Höhe» mit Linien / Fläche, Farben aus der Skizze, Skala passt sich dem sichtbaren Gelände an (statt fest), Höhe beim Antippen, graue Schutzgebiete (Besitzer 23.12.2026); Bedienung (Ebenen-Knopf) in einem anderen Teil
# ----------------------------------------------------------------------------
# Die Stil-Dateien des Kartenpakets (karte-web-2.zip) bleiben unverändert: «Höhe» entsteht im Browser aus dem Topo-Stil.
#   * Linien: die Ebene topo_hk bekommt ihre Farbe aus «ele»; unter Zoom 11 gibt es keine Höhenlinien im Paket, dort färbt
#     schwach die Fläche (sie blendet beim Hineinzoomen aus).
#   * Fläche: Ebene «kq-hoehe» (color-relief, MapLibre 5) aus dem Relief der Topo-Karte, unter Wasser, Wegen und Linien.
#   * Skala: 2–98 % der Höhen im Ausschnitt, auf glatte Zahlen gerundet, mindestens 45 m; nach dem Schieben / Zoomen, nicht währenddessen.
#   * Bergtal (639zzzzzt): gleiche Funktionen, Höhen aus dessen Kacheln.
#   * Gemerkt pro Browser: mw-kq-style = "hoehe", mw-kq-hoehe = "linien" | "flaeche". Nach jedem Wechsel kommt das Ereignis
#     «kq-ansicht» (document). Die kleinen Karten auf anderen Seiten kennen «hoehe» nicht und zeigen die Vorgabe.
_HX_HOEHE = {
    "Tap on the map": ("Tippe auf die Karte", "Touche la carte", "Tocca la mappa", "Tutga la charta"),
    "Colours of the heights": ("Farben der Höhen", "Couleurs des altitudes", "Colori delle quote", "Colurs da las autezzas"),
    "no height here": ("hier keine Höhe", "pas d’altitude ici", "nessuna quota qui", "nagina autezza qua"),
}
hx_register(_HX_HOEHE)
WEB_UI_LOCAL.update({"mw-kq-style", "mw-kq-hoehe", "mw-kq-3d"})    # the last choice is per device (owner 23.12.2026), not copied to the others

# Umriss des Gebiets mit echten Höhendaten (aus den Höhenlinien des Topo-Pakets topo-ch-2 bestimmt, reicht stellenweise etwas über
# die Landesgrenze; auf ~100 m vereinfacht): Schritte in 1/10000 Grad (Ost, Nord). Ausserhalb hat das Relief nur aufgefüllte
# Werte, keine echten Höhen – dort keine Farbe und keine Zahl.
HOEHE_UMRISS_JS = "105005,469458-178,19-55,37-28,47-233,5-76,14-68,66,0,196-55,10-55,37-21,47-48,9-48,33-27,52-385,9-89-80-76-14-110,10-27-47-48-33-69-9,7-71-34-60-48-33-62-14-28-42-48-33-55-10-20-182-69-66-103-19-487,10-14-113-62-52-48-9-14-19-20-347-21-33-48-33-75-14-248,10-34-136-48-33-76-14-501,18-62,14-48,33-27,47-295,10-62,37-21,33,0,103-55,14-48,33-20,47-48,10-55,37-28,47-144,0-165,19-55,37-20,43-62,14-48,32-21,47-549,14-83,43-27,51-172,10-55,37-20,42-62,14-69,66,7,187,28,47,48,33,55,9,13,57,7,220-55,9-61,52-7,117-248,18-61-9-371,9-83,43-20,46-62,14-48,33-21,47-659,19-55,14-48,32-20,43-62,14-48,32-21,42-480,10-76,9-62,33,0,869-391,369-138,410,117,257-171,111,20,61-405,5,89,93,48,102,234,117,75,65,83,195,13,10,103-38,0,126-82-23,69,84,171,130,254,18,152,52,96,97,13,107-20,37-124,51-82,79-14,154-55,116,14,37,103,79,55,0,27,19,0,130-55,4-116-23-69,0-76,23-55,37-27,56-103,19-82,46-83-23-68,0-42,18-55,84,21,46-76-9-144,93-34,464-639,97-1009,690-1380,384-419-37-254,23-131-14-6,33,20,46-96,0-62,14-48,32-20,46-21-4,0-56-48,5-103-33-213,47-227,106-199-9-528,83-440-134-62-51-309-120-41,23-364,0-151,14-62,37-20,32,7,365-227,23-41,28-28,0-13,23-83,28-13,51-62,4,20-41-55-28,7,46-27,19-62-9-55,41,14,9,110-9-21,42,7,55-89,14-90,51-20-5-41,37-158,5-7-23,20-14,55-5,42-23-21-14,7-55-117-14-41-51-48,5-21-33-41-4-14-23,14-70-69,56-219,97-62,51-7,41,21,33,48,32,61,9-20,28-7,69-103,55-34,51-138,33-48,46-103,9-62,51-6,69-28,4-62,51-89,5-62,37-20,32,0,106-282,5-68-14-76,14-261-5-62,9-55-9-61,9-76-9-62,23-20-18-35,4-27-23,0-78-69-65-178-41-103-56-186-9-123,9-28-46-62-37-192-9,14-83-28-46-55-37-61-9-28-46-48-33-62-9-7-194-20-32-83-42-116,0-21-37-62-41-41-10-62-60,0-74,21-27-21-148,35-42-7-106,48-9,55-37,20-42,90-42,20-55,41,9,28,42,55,37,82-51,83,9,27-9,82-88-6-69,27-61,41-9,69-65-21-64-171-112-83-18,7-185-20-33-83-41-206,4-62,37-20,47-227,4-110-74-55-14-302,0-89,47-34,46-48-5-48-46-69,46-117,47-20,50,20,98,34,4,0,79-48,0-27-46-34,23-117,23-151-19-41,51,20,42-123-14-69,33-62-10-172,10-61-19-76,23-240,0-7-51,96-14-82-92-103-37-103-79-158,19-124-74-27,60-21,0-34-56-48-32-76-14-82,14-110-88-62-19,0-9,69-9,34-37-20-70-97-46-55,0-48,18-34,42,0,32-124,10-61-33-55-4-21-33-82-41-76,0-75,23-653,4-61-27-103-10,6-51-61-60-158,19-83,37-34,65,41,60-27,97,62,28-49,69,0,42-68-5-76,14-48,33-20,41-28,10-254,0,0-74-192-56-192,51-83-23-75-172-103-55-48-60-357-79-76-42-316-32-247-88-131,0-109,27-76,93-110,28-68,65,109-5,90-23,20,42,48,32,199,19-13,27,13,75-27,64,34,51,90,42,41,93,0,64-28,33-61-9-186,9-20-51-83-42-75-9-124,14-158-5,62-65-199-129-110,14-7,64-55,19-21,69-68-23-55,0-62-37-96-4,0-14,82-42,21-56-165,14-103-55,7-70-213-88-130,47-35-33,0-74-41-46-55,4-165-69,21-130-21-28,14-269-20-32-83-42-178-5-103,19-83,74-185,0-28-28,21-42-69-74-13-69,48,0-14-47,34-42-13-88-62-51-62-14-21-51-48-32-68-10-21-37-55-37-75-14-282,9-62,38-27,46-481,5-55-10-20-37-48-32-158-23-227,13-62,38-20,51-357,0-42-14-103,9-68,65,7,65,34,42-7,56,69,65,89,9,55,42,48,9-21,134,28,38-14,18-117-9-137,9-48-18-69,0-48,18-82-5-76,14-116,79-110,0-110-14-21-37-82-42-89-9-289,9-55-23-75,0-103,33-48,32-21,37-110-28-34,19-69,0-41,19-48-38-48-9-83,5-61,42-42-10-27-41-96-51-14-56,21-56,0-56-21-27,7-75,76-37,20-32-7-42-62-51-116-9,13-84-34-56-41-28-247-27,13-28-13-89,27-37-20-60-83-42-171,0-21-116-69-56-75-14-110,5-7-209-62-52-41-9-27-70,6-93,62-28,206,5,28,51,82,42,76,0,82-19,69,19,714,0,68,56,103,9,35-9,62-56,61-9,48-33,21-32-21-61-48-32-61-10-21-51-41-28-144-28-55,5,13-28-13-149-76-70-96-18-137,14-158-14-83,9-110-19,7-536-20-32-48-33-62-9-28-51-109-56-14-28-55-38-41-9-83-75-103-18-89,0-7-103-20-33-90-46-82-80-69-9-20-47-48-32-55-10,0-168-69-65-76-33-68-4-48-66-186-107-103-14-158,5-89-43-55-46-75-19-14-28-89-47-28-28-7-93-61-52-76-14-117,0-7-117-61-51-62-14,14-140-7-136-21-33-82-42-151-5-28-46-48-33-62-14-20-70-110-66,7-65-69-66-34-9-117,9-117-84-110,0-48-14-158,4-27-51-62-38-268-4-130-71-96,5-69,52-89,9-55-19-62-61-69-18-20-47-110-61-21-38-55-37-54-14-62-61-69-14-21-42-82-43-21-32,0-240,69-9,192-141,14-281,34-43,0-37-48-71-48-32-68-10-21-66-48-32-62-10,89-117-20-80-69-47,28-85-21-94,69-9,55-38,20-61-27-47-48-33-55-9-7-99-21-33-82-42-282-10-20-42-89-42-28-47-48-33-76-14-20-48-48-32-62-10-21-52-109-56-21-38-55-37-55-19-130-5-76-61-124-5-116-85-117-9-34-57-48-33-21-70-62-43-48-9-75-57-124-4-41-19-7-90-69-66-103-19-75,10-41-76-83-61-123-56-21-48-330-207-137-10-69-89-61-43-55-14,13-28-6-189,68-9,48-33,21-43,55-9,48-33,27-52,0-85,28-57-268-227-21-38-55-42-89-151-220-138-13-28,13-341-20-33-103-52-7-165,69-19,48-33,20-43,138,5,75-15,158-99,21-62,82-14,48-33,55-9,48-38,96-5,69-52,62,52,89-90-96-76-21-76-55-23-20-43-117-47-21-86-103-109-20,24-76-57,35-33,0-157-42-14-137-109,28-43-14-47,62-57-48-33,0-19,75,23,89-99-6-57,20-15-89-71-96-33-131,85-178-52-83,38-34-9-75-67-69,5-48-24-76,19-82-52-124-24-89-76-76,57-48,5-103-95-34-10-110,10-48-38,0-14,83-48-21-43,14-42-48-24-21-62,89-33,0-34,48-71,7-90-20-33-62-38-48-67,7-90-21-34-117-71,0-152,35-15,212,5,28,14-7,43,41,48,165,71,103-5,69-52,137,5,82-33,55,33,131-14,20,38,48,33,90,9,116,39,103-10,103-57,21-38,117,24,96-29,96,5,96-14,21,71,151,100,123,19,69-10,41,57,48,34,55,14-7,109,76,62,55,24,0,9-34-4-35,14,48,52,76,15,69,66,144,71,144-14,14-47,13,0,28,47,55,38,75,14,76-9,68,24,76,57,82,23,7,34,90,99-28,34,76,85-28,95,21,57-28,5,0,33-34,0,0-38-76,5,7,57-48,33-185-142-89-24-35,28-7,38,69,34,0,14-103-29-82,57-96,119,20,47,69,29,48,47-7,76,27,48-54,52-49-14-233,90,309,441,817,431,906,118,934,407,1614-19,1353-270-158-312-42-19-89,0,0-104-20-33-48-34-62-14-21-42-48-34-62-14,7-185,62-9,48-33,21-33,0-105,61-9,62-52,7-114,185-14,76-72,0-94,82,4,110-14,48-33,21-38,96-48,21-61-21-33-75-38-28-53-117-57,0-85-20-33-48-34-62-9,0-105-21-33-48-33-55-10-27-47-48-33-55-15,0-175,82-48,21-67-21-33-82-47-14-29-55-38-55-9,0-153,124-95,14-119,54-9,49-34,27-47,604,0,83-43,20-62-62-62,7-638,673,0,83-43,20-48,62-9,62-62,55-14,55-39,20-33,7-200,144,0,90-48,20-33,7-258,14-19,48-10,48-33,21-43,54-14,49-34,34-138-7-82,55-9,48-34,21-52,61-10,48-33,21-34,0-95,62-14,48-34,21-33,0-101,61-14,48-33,21-39,62-19,48-33,20-34,7-100,378,0,82,81,76,14,158-14,96-81,378,5,0,100,20,33,48,34,55,9,21,48,48,34,96,14,343-5,7,105,21,34,48,33,48,10,27,43,90,48,425-5,83-43,27-43,186-10,48-33,20-48,261,0,7,105,69,67,75,14,241-4,20,47,48,34,62,9,21,43,48,34,96,14,82-5,35,139,48,33,48,10,20,38,55,38,90,19,487-4,0,52,21,34,82,43,89-5,55-34,398,5,419-14,62-38,28-43,137-5,96-48,21-33,0-182,55-9,55-39,27-47,391,0,21,43,48,33,158,14,76-14,89-81,680,5,75-15,137,15,21,43,48,33,62,10,7,372,68,67,62,9,0,101,21,33,82,43,790,0,20,38,55,38,55,15,21,43,48,33,62,10,13,190,21,34,48,33,55,10,21,42,55,39,61,14-6,95-55,10-69,66,0,201,21,33,48,33,55,10,27,43,48,33,185,9,21,39,69,42,309,10,20,43,48,33,55,10,7,104,21,34,82,42,158,0,21,43,110,57,0,272,68,66,62,14,7,181-62,14-48,34-21,33,0,100-61,14-48,33-21,33,7,91-14,14-48,9-48,34-21,38-68,19-48,33-28,47-48,10-62,52,0,124,69,66,55,9,7,100,20,33,48,34,103,19,461-10,34,43,62,38,178,9,14,114,62,52,61,10,0,99,69,67,76,14,247,5,0,184,69,67,322,9,21,48,48,33,62,14,13,384,62,52,62,9,21,43,48,33,62,9,20,48,48,33,69,19,14,28,89,48,220,9,68-9,21,47,82,42,302,0,83-42,20-33-13-630,75-52,21-66-21-34-82-42-7-289-62-52-69-24-6-104-62-53-62-23-7-252,62-24,69-66-7-280,61-14,49-34,20-47,62-10,48-33,21-43,178-14,55-38,28-47,254,0,55-15,48-33,20-33,0-190,186-15,48-33,27-47,55-10,48-33,21-33-7-191,151-4,89-48,21-33,0-100,55-10,68-66,0-105,275-5,96-52,28-38,233,0,69-14,48-34,27-47,144,0,21,14,185-48,110,129,158,105,117-134-165-9-14-62,227,0,55-14,48-34,21-43,405-9,82-43,21-43,55-14,62-53,6-123-68-67-62-10-7-100-21-33-48-34-61-14-21-38-48-33-62-15-20-52-110-81-7-320,377,0,76-14,48-33,21-39,96-52,20-53,69-9,48-34,21-38,164-19,62-38,21-34,0-191,75,0,35,20,123-110,69-10-34-86,27-5,69-57,7-201,82-43,21-62-21-33-75-39-21-43-48-33-62-10-14-14-7-110,21-57-21-29,0-72,268,0,62,58,103,9,89-53,220-33,48-34,21-47,425-5,49,9,123-14,21,57,7,240,61,52,69,15,0,95,21,34,48,33,48,10,82,81,55,10,34,133,48,34,55,9,7,96-55,14-48,34-20,48-69,9-48,34-27,47-158,10-62,38-35,48-157,5-76,57,0,291-69,43-20,62,68,67,158,24,7,143-7,29-68,9-69,57-7,48,28,43,0,205,20,33,48,34,55,9,35,48,61,38,302,0,7,100,21,33,48,34,62,14,7,343,27,62,48,33,62,14,14,29,55,38,75,14,117,0,0,100,69,67,68,14,21,43,48,33,62,10,20,38,55,38,179,9,20,38,55,38,62,15,7,185,21,33,48,34,61,14,21,43,48,33,62,9,0,95,75,72,97,14,96-5,13,285,69,62,62,14,0,100,20,33,49,33,61,10,28,42,48,34,55,9,14,209,61,52,69,19,14,446-124,9-75,57,0,57,75,57,7,94-62,10-62,52,7,293-62,15-68,66,14,123,61,52,62,19,14,364,20,33,83,43,158,4,20,38,62,38,131,5,20-19,192,9,62-37,21-34,14-99-21-33,0-57,62-19,55-37,27-43,254-5,76-14,41,14,137-4,62,37,89,5,83-42,20-34-6-236-21-38-48-33-69-19,0-166,103-56,21-34-14-374,185-14,49-33,20-48,62-14,48-33,21-47,55-10,48-33,20-33,0-86,103-66,21-33,0-85,103-62,20-48,186-14,48-33,27-52,399-5,89-47,34-48,488-9,96,76,48,14,261-5,48-14,103,14,130-5,7,114,62,52,69,15,6,185,21,33,62,38,563-5,21,43,61,38,186,4,20,43,48,33,55,10,28,42,48,33,75,15,254-10,21,48,96,47,179-14,62-38,20-43,103-9,96,66,90,5,89-48,13-28,55-10,69-66-14-280,55-14,69-66-7-275,103-53,21-57,123,5,193-24,48-33,20-38,55-19,62-52,7-109-28-43-48-33-62-10,0-99,55-10,48-33,21-48,55-9,48-33,21-48,48-9,219-5,28,43,48,33,76,14,501-14,27,43,48,33,62,14,7,100,21,33,48,33,61,10,21,43,48,33,69,14,0,90-55,15-62,52,0,118-55,10-62,52-7,123-54,10-49,33-34,52-89,43-21,47-55,10-48,33-20,48-62,9-48,33-21,33,7,109,21,34,61,38,179,4,14,185,75,71,186,14,20,408-27,47-76,38-27,52-790,19-89,47-21,47-55,10-48,33-20,33,41,827,69,67,61,14,21,37,48,34,62,9,7,85,27,52,48,33,62,9,21,43,48,33,68,14,7,184,69,66,130,14,193-9,20,42,62,38,227,10,398-24,68-66-6-288,82-9,48-33,28-52,274-15,69-66,0-108,275-5,20-14,117,9,82-42,28-52,130,0,76,71,89,19,151-19,48-33,21-48,110-4,82,61,103,10,82-43,14-28,55-10,48-33,21-57,261-9,27,43,55,37,62,10,7,99,20,33,48,33,69,10,41,726-62,10-48,33-20,47-62,14-48,33-28,52-164,0-48,23-172-18-172,18-75,71,7,193-83,43-20,61,20,33,48,33,48,9,14,29,55,37,69,19,13,363,21,33,48,33,62,9,27,42,48,33,69,19,14,254-90,52-20,61,20,33,90,42,20,42,48,33,83,19,14,273,68,65,55,10,14,33,27,577,28,66,48,33,69,18"

HOEHE_CSS = """
.kqh-l,.kqh-h{position:absolute;z-index:4;background:rgba(28,28,30,.94);color:#fff;border-radius:12px;pointer-events:none;font:500 16px/1.3 -apple-system,BlinkMacSystemFont,system-ui,sans-serif}
.kqh-l[hidden],.kqh-h[hidden]{display:none}
.kqh-l{left:10px;right:10px;bottom:24px;max-width:460px;padding:10px 12px 7px}
.kqh-l i{display:block;height:12px;border-radius:6px}
.kqh-l div{display:flex;justify-content:space-between;font-size:13px;font-weight:400;margin-top:4px;color:#d1d1d6}
.kqh-h{left:66px;top:10px;min-height:46px;box-sizing:border-box;display:flex;align-items:center;padding:0 13px;border-left:6px solid transparent;max-width:calc(100% - 130px)}
body.light .kqh-l,body.light .kqh-h{background:rgba(255,255,255,.95);color:#1c1c1e;box-shadow:0 1px 4px rgba(0,0,0,.25)}
body.light .kqh-l div{color:#48484a}
#kq-map.kq-fs .kqh-l{bottom:calc(24px + env(safe-area-inset-bottom,0px));left:calc(10px + env(safe-area-inset-left,0px));right:calc(10px + env(safe-area-inset-right,0px))}
#kq-map.kq-fs .kqh-h{top:calc(10px + env(safe-area-inset-top,0px));left:calc(66px + env(safe-area-inset-left,0px))}
"""

HOEHE_JS = r"""
// 639zzzzzzh: the view «Höhe» of the big map (Switzerland and Bergtal) - contour lines in the colour of their height, or the terrain coloured
(function () {
  const K = window.KQ; if (!K || K.hoeheArt) return;
  const TX = /*KQHTX*/{}, T = k => { let l = "de"; try { l = LANG || "de"; } catch (e) {} return (TX[l] || {})[k] || k; };
  // the seven colours of the approved sketch, the same on the dark and the light page; they spread over the heights in view (lo … hi)
  const C = ["#34c759", "#a6d644", "#ffd60a", "#ff9500", "#ff453a", "#d648aa", "#af82ff"], B = {lo: 400, hi: 3000};
  const mass = i => B.lo + (B.hi - B.lo) * i / 6;
  const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const berg = () => !!(window.BK && BK.mode === "berg" && BK.on && BK.meta);
  const pref0 = K.pref, topo0 = K.isTopo, file0 = K.file, style0 = K.styleOf, re0 = K.restyle, MARK = "#hoehe";
  K.hoeheDa = () => berg() || !!(K.on && K.topo && K.layers && K.layers.topo && K.layers.relief);
  const an = K.isHoehe = () => K.hoeheDa() && get("mw-kq-style") === "hoehe";
  K.pref = () => an() ? "hoehe" : pref0();
  K.isTopo = () => an() || topo0();                       // the same package: credit, legend of the hiking paths
  K.cur = () => an() ? "hoehe" : (K.isSwt() ? "swt" : (topo0() ? "topo" : "std"));
  K.hoeheArt = () => get("mw-kq-hoehe") === "flaeche" ? "flaeche" : "linien";
  K.file = () => { const f = file0(); return an() ? f + MARK : f; };
  // outside of this outline the relief of Switzerland only holds filled-in values: no colour, no number there
  const RAND = (() => { const n = ("/*KQHRAND*/".match(/-?\d+/g) || []).map(Number), r = []; let x = 0, y = 0; for (let i = 0; i + 1 < n.length; i += 2) { x += n[i]; y += n[i + 1]; r.push([x / 1e4, y / 1e4]); } if (r.length) r.push(r[0]); return r; })();
  const rand = () => { if (!berg()) return RAND; const b = BK.meta.bounds; return [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]]]; };
  const drin = (lon, lat, R) => { let c = !R.length; for (let i = 1; i < R.length; i++) { const a = R[i - 1], b = R[i]; if ((a[1] > lat) !== (b[1] > lat) && lon < (b[0] - a[0]) * (lat - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  const HK = {topo_hk: 1, "bk-hk": 1}, HT = {topo_hk_label: 1, "bk-hk-text": 1}, WR = {topo_wege_casing: 1, "bk-wege-r": 1}, WG = {topo_wege_1: 1, topo_wege_23: 1, "bk-wege-1": 1, "bk-wege-23": 1, "bk-geheim-weg": 1};
  // what differs between «Linien» and «Fläche» or between two places is only paint: no new style, no flicker
  const paint = () => { const d = K.dark(), fl = K.hoeheArt() === "flaeche", r = [].concat(...C.map((c, i) => [mass(i), c])), col = ["interpolate", ["linear"], ["get", "ele"], ...r];
    const li = {"line-color": fl ? (d ? "#0c0e10" : "#2a2622") : col, "line-opacity": fl ? (d ? 0.6 : 0.5) : 1}, tx = {"text-color": fl ? (d ? "#ffffff" : "#1c1c1e") : (d ? col : "#3a3a3c")};
    const rc = {"color-relief-color": ["interpolate", ["linear"], ["elevation"], 100, "rgba(0,0,0,0)", 150, C[0], ...r]}, op = d ? 0.68 : 0.62, B_ = berg();
    const nah = (a, b) => fl || B_ ? (fl ? a : 0) : ["interpolate", ["linear"], ["zoom"], 10.6, b, 11.4, 0];
    return {topo_hk: li, "bk-hk": li, topo_hk_label: tx, "bk-hk-text": tx, "kq-hoehe": Object.assign({"color-relief-opacity": nah(op, 0.45)}, rc),
      "kq-hoehe-w": Object.assign({"color-relief-opacity": fl ? op : 0.45}, rc), "kq-hoehe-r": {"fill-opacity": nah(1, 1)}}; };
  // w = interpolate over the zoom: a coloured line must be wider than a brown one to show its colour
  const dicker = (w, f) => w.map((v, i) => i > 3 && i % 2 === 0 ? ["*", v, f] : v);
  // a topo style (Switzerland or Bergtal) -> the view «Höhe»
  K.hoeheStil = s0 => { if (!an()) return s0;
    const s = JSON.parse(JSON.stringify(s0)), P = paint(), B_ = berg(), d = K.dark(), src = B_ ? "dem" : "relief", R = rand(), at = s.layers.findIndex(l => l.id === (B_ ? "bk-relief" : "water"));
    const grund = B_ ? (d ? "#1d2125" : "#f6f4ee") : (s.layers.find(l => l.id === "earth") || {paint: {}}).paint["fill-color"] || (d ? "#1d2125" : "#f6f4ee");
    const neu = [{id: "kq-hoehe", type: "color-relief", source: src, paint: {}}, {id: "kq-hoehe-r", type: "fill", source: "kq-rand", paint: {"fill-color": grund, "fill-antialias": false}}];
    if (!B_) {
      // «?f=1»: a missing relief tile comes as 0 m (an empty answer would leave the tiles beside it unfinished)
      s.sources.relief.tiles = s.sources.relief.tiles.map(u => u + "?f=1");
      // the relief starts at zoom 8: for the whole country («weit») the same tiles once more, drawn smaller
      s.sources["kq-weit"] = Object.assign({}, s.sources.relief, {tileSize: 64, maxzoom: s.sources.relief.minzoom}); neu[0].minzoom = 7;
      neu.unshift({id: "kq-hoehe-w", type: "color-relief", source: "kq-weit", maxzoom: 7, paint: {}}); }
    const w = B_ ? [-1, -1, 1, 1] : [3, 44, 13, 49.5];
    s.sources["kq-rand"] = {type: "geojson", data: {type: "Feature", properties: {}, geometry: {type: "Polygon", coordinates: [[[w[0], w[1]], [w[2], w[1]], [w[2], w[3]], [w[0], w[3]], [w[0], w[1]]]].concat(R.length ? [R] : [])}}};
    s.layers.splice(at < 0 ? 1 : at, 0, ...neu);
    s.layers.forEach(l => { const p = l.paint = Object.assign({}, l.paint, P[l.id]);
      if (HK[l.id]) p["line-width"] = dicker(p["line-width"], d ? 1.5 : 2);
      // the hiking paths (yellow / red / blue) must not be taken for a contour line: wider, on a white band
      if (WR[l.id]) Object.assign(p, {"line-width": dicker(p["line-width"], 1.45), "line-color": "#ffffff", "line-opacity": 0.92}); if (WG[l.id]) p["line-width"] = dicker(p["line-width"], 1.35);
      if (d && /^(places_|pois|earth_label|bk-orte)/.test(l.id)) Object.assign(p, {"text-color": "#f2f2f7", "text-halo-color": "#101214", "text-halo-width": 1.6}); });
    return s; };
  K.styleOf = f => !f.endsWith(MARK) ? style0(f) : style0(f.slice(0, -MARK.length)).then(K.hoeheStil);
  const farben = () => { const m = window.KQMAP; if (!an() || !m) return; const P = paint();
    Object.keys(P).forEach(id => { if (m.getLayer(id)) Object.keys(P[id]).forEach(p => m.setPaintProperty(id, p, P[id][p])); }); };
  K.setHoeheArt = v => { put("mw-kq-hoehe", v === "flaeche" ? "flaeche" : "linien"); farben(); melden(); };
  const melden = () => { zeigen(); document.dispatchEvent(new CustomEvent("kq-ansicht")); bald(); };
  K.restyle = () => { re0(); melden(); };
  // ---- the heights: the relief tiles (terrarium) are read in the browser, the same addresses as the map uses ----
  const KA = new Map();
  const quelle = () => { if (berg()) return {z: ((s_) => s_ ? [s_.minzoom, s_.maxzoom] : [11, 15])(window.KQMAP && KQMAP.getSource("dem")), u: location.pathname.replace(/\/karte\/?$/, "") + "/karte/berg/" + BK.key + "/dem/", e: ".png"};
    const L = K.layers.relief; if (!L || !L.key) { const s = window.K3 && K3.src && K3.src(); return s ? {z: [s.minzoom, s.maxzoom], u: s.tiles[0].split("{z}")[0], e: ".png"} : {z: [0, 0], u: "", e: ""}; } return {z: L.z, u: "/karte/t/" + L.key + "/relief/", e: "." + (L.ext || "webp") + "?f=1"}; };
  const kachel = (Q, z, x, y) => { const u = Q.u + z + "/" + x + "/" + y + Q.e; if (KA.has(u)) return KA.get(u);
    const p = fetch(u).then(r => { if (r.status !== 200) throw 0; return r.blob(); }).then(b => createImageBitmap(b, {premultiplyAlpha: "none", colorSpaceConversion: "none"})).then(b => {
      const c = document.createElement("canvas"); c.width = b.width; c.height = b.height; const g = c.getContext("2d", {willReadFrequently: true}); g.drawImage(b, 0, 0);
      return {n: b.width, d: g.getImageData(0, 0, b.width, b.height).data}; });
    KA.set(u, p); if (KA.size > 40) KA.delete(KA.keys().next().value); p.catch(() => KA.delete(u)); return p; };
  const lage = (lat, lon, z) => { const n = 1 << z; return [(lon + 180) / 360 * n, (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * n]; };
  const wertIn = (k, fx, fy) => { const px = Math.max(0, Math.min(k.n - 1.001, (fx - Math.floor(fx)) * k.n - 0.5)), py = Math.max(0, Math.min(k.n - 1.001, (fy - Math.floor(fy)) * k.n - 0.5)), i = Math.floor(px), j = Math.floor(py), u = px - i, v = py - j;
    const h = (a, b) => { const o = (b * k.n + a) * 4; return k.d[o] * 256 + k.d[o + 1] + k.d[o + 2] / 256 - 32768; };
    const e = (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; return e > 100 && e < 4700 ? e : null; };
  K.hoeheAt = (lat, lon, z) => { if (!K.hoeheDa() || !drin(lon, lat, rand())) return Promise.resolve(null);
    const Q = quelle(); z = z || Q.z[1]; const [fx, fy] = lage(lat, lon, z); return kachel(Q, z, Math.floor(fx), Math.floor(fy)).then(k => wertIn(k, fx, fy)).catch(() => null); };
  // many heights at once (639zzzzzzi, «Tour abspielen»): P = [[lat, lon], …] -> a function (lat, lon) -> metres | null that needs no waiting.
  // The zoom goes down until at most «max» tiles are needed.
  K.hoeheFeld = (P, max) => { const Q = quelle(), M = new Map(); let z = Math.min(Q.z[1], 13), ids;
    for (;; z--) { ids = new Set(P.map(p => { const f = lage(p[0], p[1], z); return Math.floor(f[0]) + "/" + Math.floor(f[1]); })); if (ids.size <= (max || 40) || z <= Q.z[0]) break; }
    return Promise.all([...ids].map(id => { const [x, y] = id.split("/").map(Number); return kachel(Q, z, x, y).then(k => M.set(id, k)).catch(() => {}); })).then(() => (lat, lon) => {
      const f = lage(lat, lon, z), k = M.get(Math.floor(f[0]) + "/" + Math.floor(f[1])); return k ? wertIn(k, f[0], f[1]) : null; }); };
  K.hoeheDrin = (lat, lon) => drin(lon, lat, rand());
  // ---- the scale follows the terrain in view: after a move, not while moving; a small move keeps the colours ----
  const STUFEN = [15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1200, 1500];
  K.hoeheSkala = (a, b) => { for (const s of STUFEN) { const r = s < 50 ? 10 : (s < 100 ? 20 : 50), lo = Math.floor(a / r) * r; if (lo + 3 * s >= b) return {lo, hi: lo + 3 * s}; } return {lo: 0, hi: 4500}; };
  let tm = 0, nr = 0;
  const bald = () => { clearTimeout(tm); if (an()) tm = setTimeout(messen, 120); };
  function messen() {
    const m = window.KQMAP; if (!m || !an()) return; const me = ++nr, c = m.getCanvas(), w = c.clientWidth, h = c.clientHeight, Q = quelle(), R = rand();
    const kipp = m.getPitch() > 20, E = []; if (kipp) for (let i = 0; i < 6; i++) for (let j = 0; j < 7; j++) E.push(m.unproject([(i + 0.5) / 6 * w, (0.3 + 0.7 * (j + 0.5) / 7) * h]));   // tilted: what really stands there, without the horizon
    else [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(p => E.push(m.unproject([p[0] * w, p[1] * h])));
    let z = Math.max(Q.z[0], Math.min(Q.z[1], Math.floor(m.getZoom()) + 1)); const lo = Math.min(...E.map(e => e.lng)), hi = Math.max(...E.map(e => e.lng));
    while (z > Q.z[0] && (hi - lo) / 360 * (1 << z) > 4) z--;
    const P = kipp ? E.filter(e => drin(e.lng, e.lat, R)).map(e => [e.lat, e.lng]) : []; if (!kipp) for (let i = 0; i < 22; i++) for (let j = 0; j < 28; j++) { const u = (i + 0.5) / 22, v = (j + 0.5) / 28, q = k => (E[0][k] * (1 - u) + E[1][k] * u) * (1 - v) + (E[2][k] * (1 - u) + E[3][k] * u) * v, lng = q("lng"), lat = q("lat"); if (drin(lng, lat, R)) P.push([lat, lng]); }
    Promise.all(P.map(p => { const [fx, fy] = lage(p[0], p[1], z); return kachel(Q, z, Math.floor(fx), Math.floor(fy)).then(k => wertIn(k, fx, fy)).catch(() => null); })).then(V => {
      V = V.filter(x => x != null).sort((x, y) => x - y); if (me !== nr || V.length < 8) return;
      const a = V[Math.floor(V.length * 0.02)], b = V[Math.floor(V.length * 0.98)], S = K.hoeheSkala(a, b);
      if (B.ok && a >= B.lo - 1 && b <= B.hi + 1 && S.hi - S.lo > (B.hi - B.lo) * 0.7) return;
      if (S.lo === B.lo && S.hi === B.hi) { B.ok = 1; return; }
      Object.assign(B, S, {ok: 1}); farben(); zeigen(); });
  }
  K.hoeheBereich = () => [B.lo, B.hi];
  K.hoeheFarbe = h => { const t = Math.max(0, Math.min(5.9999, (h - B.lo) / (B.hi - B.lo) * 6)), i = Math.floor(t), c = C.map(x => [1, 3, 5].map(j => parseInt(x.slice(j, j + 2), 16)));
    return "rgb(" + c[i].map((q, j) => Math.round(q + (c[i + 1][j] - q) * (t - i))).join(",") + ")"; };
  // ---- the scale at the bottom and the height top left (only in the view «Höhe») ----
  let leg = null, box = null, last = null;
  const el = (cls, host) => { const d = document.createElement("div"); d.className = cls; host.appendChild(d); return d; };
  function zeigen() {
    const host = document.getElementById("kq-map"); if (!host) return; const v = an();
    if (!leg) { if (!v) return; leg = el("kqh-l", host); leg.id = "kq-skala"; leg.setAttribute("role", "img"); box = el("kqh-h", host); box.id = "kq-hoehe"; box.setAttribute("aria-live", "polite"); }
    leg.hidden = box.hidden = !v; host.classList.toggle("kqh", v); if (!v) return;
    leg.setAttribute("aria-label", T("Colours of the heights") + ": " + B.lo + "–" + B.hi + " m"); leg.textContent = "";
    const i = document.createElement("i"); i.style.background = "linear-gradient(90deg," + C.join(",") + ")"; leg.appendChild(i);
    const r = document.createElement("div"); [0, 2, 4, 6].forEach(k => { const s = document.createElement("span"); s.textContent = Math.round(mass(k)) + (k === 6 ? " m" : ""); r.appendChild(s); }); leg.appendChild(r);
    wert();
  }
  function wert() { box.textContent = !last ? T("Tap on the map") : (last.h == null ? T("no height here") : Math.round(last.h) + " m" + (last.see ? " · " + kqT("kind-lake") : ""));
    box.style.borderLeftColor = last && last.h != null ? K.hoeheFarbe(last.h) : "transparent"; }
  K.hoeheTipp = (m, e) => { if (!an()) return; const W = ["water", "bk-see", "bk-geheim-see"].filter(l => m.getLayer(l)), see = !!(W.length && m.queryRenderedFeatures(e.point, {layers: W}).some(f => f.geometry.type !== "LineString"));
    // Bergtal: a tap on the sign of a place means the place (like the line under the map)
    const O = ["bk-orte", "bk-geheim"].filter(l => m.getLayer(l)), o = O.length && m.queryRenderedFeatures(e.point, {layers: O})[0], ll = o ? o.geometry.coordinates : [e.lngLat.lng, e.lngLat.lat];
    const me = last = {h: null, see}; K.hoeheAt(ll[1], ll[0]).then(h => { if (last !== me) return; me.h = h; wert(); }); };
  // the big map of either world is there (Bergtal calls it itself, 639zzzzzt)
  K.hoeheMap = m => { m.on("click", e => K.hoeheTipp(m, e)); m.on("moveend", bald); m.on("style.load", () => { farben(); bald(); }); m.on("resize", bald); zeigen(); bald(); };
  const make0 = K.make; K.make = (b, o) => make0(b, o).then(m => { if (b.id === "kq-c") { window.KQMAP = m; K.hoeheMap(m); } return m; });
})();
"""


def _pf_639zzzzzzh(html, active, page):                          # PAGE_FILTERS: only the big map /karte (after the script of 639zzq)
    if "/*KQPAGE*/" in page and "window.KQ =" in html and "K.hoeheArt" not in html:
        tx = {L_: {k: v[i_] for k, v in _HX_HOEHE.items()} for i_, L_ in enumerate(("de", "fr", "it", "rm"))}
        js = HOEHE_JS.replace("/*KQHTX*/{}", json.dumps(tx, ensure_ascii=False).replace("</", "<\\/"), 1).replace("/*KQHRAND*/", HOEHE_UMRISS_JS, 1)
        html = html.replace("</head>", "<style>" + HOEHE_CSS + "</style><script>" + js + "</script></head>", 1)
    return html


PAGE_FILTERS.append(_pf_639zzzzzzh)


# ---- the manual: one point after the offline map (5 languages) ---------------------------------------------------------------------
_HELP_HOEHE = {
    "de": ("🌈 Karte «Höhe»", "(Mehr → 🗺 Karte, Kartenwahl «Höhe»; Schweiz mit Topo-Karte und Bergtal): die Farbe zeigt die Höhe, als farbige Höhenlinien («Linien») oder als eingefärbtes Gelände («Fläche»). Die Farben von Grün (tief) bis Violett (hoch) verteilen sich auf das Gelände, das gerade zu sehen ist – auch bei kleinen Höhenunterschieden; die Skala unten auf der Karte nennt die Zahlen dazu. Dieselbe Farbe heisst darum nicht überall dieselbe Höhe: Antippen zeigt oben links die Höhe des Punkts (auf spitzen Gipfeln einige Meter zu tief). Schutzgebiete sind in dieser Ansicht grau gestrichelt."),
    "en": ("🌈 Map “Height”", "(More → 🗺 Map, map choice “Height”; Switzerland with the topo map, and the Bergtal): the colour shows the height, as coloured contour lines (“Lines”) or as coloured terrain (“Areas”). The colours from green (low) to violet (high) spread over the terrain in view – also with small differences in height; the scale at the bottom of the map gives the numbers. So the same colour is not the same height everywhere: a tap shows the height of the point top left (on sharp peaks a few metres too low). Protected areas are dashed grey in this view."),
    "fr": ("🌈 Carte « Altitude »", "(Plus → 🗺 Carte, choix de carte « Altitude » ; Suisse avec la carte topo, et Bergtal) : la couleur indique l’altitude, en courbes de niveau colorées (« Lignes ») ou en terrain coloré (« Surfaces »). Les couleurs du vert (bas) au violet (haut) se répartissent sur le terrain visible, même avec de petites différences d’altitude ; l’échelle en bas de la carte donne les chiffres. La même couleur n’est donc pas partout la même altitude : toucher la carte indique l’altitude du point en haut à gauche (quelques mètres trop bas sur les sommets pointus). Les zones protégées sont en gris, en traitillé."),
    "it": ("🌈 Mappa «Quota»", "(Altro → 🗺 Mappa, scelta della mappa «Quota»; Svizzera con la mappa topo, e Bergtal): il colore indica la quota, come curve di livello colorate («Linee») o come terreno colorato («Superfici»). I colori dal verde (basso) al viola (alto) si distribuiscono sul terreno visibile, anche con piccole differenze di quota; la scala in basso sulla mappa indica i numeri. Lo stesso colore non è quindi ovunque la stessa quota: toccando la mappa appare in alto a sinistra la quota del punto (qualche metro troppo bassa sulle cime appuntite). Le zone protette sono grigie tratteggiate."),
    "rm": ("🌈 Charta «Autezza»", "(Dapli → 🗺 Charta, tscherna da la charta «Autezza»; Svizra cun la charta topo, e Bergtal): la colur mussa l’autezza, sco lingias d’autezza coluradas («Lingias») u sco terren colurà («Surfatschas»). Las colurs da verd (bass) fin violet (aut) sa repartan sin il terren visibel, er cun pitschnas differenzas d’autezza; la scala giudim la charta mussa ils dumbers. La medema colur n’è pia betg dapertut la medema autezza: tutgar la charta mussa sura a sanestra l’autezza dal punct (insaquants meters memia bass sin pizs gizs). Ils territoris protegids èn grischs."),
}


def _help_hoehe(doc, lang):
    h_, x_ = _HELP_HOEHE[lang]
    anchor = _HELP_KQ[lang][0]
    if h_ in doc or anchor not in doc:
        return doc
    from html import escape as _e
    i = doc.find("</li>", doc.find(anchor))
    return doc if i < 0 else doc[:i + 5] + f"<li><b>{h_}</b> {_e(x_, quote=False)}</li>" + doc[i + 5:]


_hp_en_hoehe = HELP_PAGE.find('<div lang="en">')
if _hp_en_hoehe > 0:
    HELP_PAGE = _help_hoehe(HELP_PAGE[:_hp_en_hoehe], "de") + _help_hoehe(HELP_PAGE[_hp_en_hoehe:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_hoehe(HELP_X[_L], _L)


def hoehe_selftest():
    assert _HELP_HOEHE["de"][0] in HELP_PAGE and _HELP_HOEHE["en"][0] in HELP_PAGE
    assert all(len(v) == 4 and all(v) and "ß" not in v[0] for v in _HX_HOEHE.values())
    pg = kq_page()
    assert pg.count("K.hoeheArt =") == 1 and "/*KQHTX*/" not in pg and pg.find("window.KQ =") < pg.find("K.hoeheArt =")
    assert {"mw-kq-style", "mw-kq-hoehe"} <= WEB_UI_LOCAL, "per device"
    assert "/*KQHRAND*/" not in pg and len(HOEHE_UMRISS_JS) > 5000
    assert "K.hoeheArt =" not in render_page(REC_PAGE, "rec"), "small maps keep their own view"
    return "view Höhe: script, order, texts"


SELFTEST_EXTRA.append(("Map: view Höhe (639zzzzzzh)", hoehe_selftest))
