// Tiefer Schnee nur im Fenster des Spielers (Nr. haeuser-3, Punkt 2), gesetzt von scripts/schnee.gd.
// schnee_lage: x = Deckung 0 … 1 · y = Tiefe auf offener Fläche in Metern · z = Glitzern 0 … 1 · w = an (0 / 1)
// Vorgabe 0: jeder Shader, der das einbindet, zeichnet genau wie früher. Kameras von MoveEye und Wärmebild sehen die Ebenen
// 128 (main.HELPER_LAYER) und 1024 (main.FOTO_LAYER) nicht: für sie ist die Deckung immer 0.
global uniform vec4 schnee_lage;
const int SCHNEE_EBENEN = 1152;

float schnee_deckung(uint ebenen) {
	return (int(ebenen) & SCHNEE_EBENEN) == 0 ? 0.0 : schnee_lage.x * schnee_lage.w;
}
