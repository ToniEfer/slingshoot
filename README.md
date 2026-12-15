# SLINGSHOOT (nazwa robocza, wcześniej PROCA) · v0.10.0

Logiczna gra mobilna o Układzie Słonecznym: planowanie trasy sondy z asystą grawitacyjną. Element edukacyjny.
Kandydaci na nazwę (wolne wg wyszukiwania): **Deltavia** (rekomendacja), Orbitwise, Gravitour, Slingwell, Wellshot.
Zajęte: SwingBy, Orbitrix, Orbit Slinger, Slingstar, Periapsis, ΔV, Gravitura.

Prototyp: https://claude.ai/artifact/Mtm6w9VANLsuv42BCwJjSJ · lokalnie `index.html` (otworzyć w Chrome).

## Pliki
- `index.html` — zbudowany prototyp (wymaga folderu `img/`).
- `img/` — grafiki wycięte z `SLING_layout.ai` (`tools/extract_layout.py`).
- `archive/v0.6/` — poprzednia wersja (layout bez panelu).
- `src/tpl.html` — UI, rysowanie, sterowanie, efekty. `/*PHYS*/` = miejsce na fizykę.
- `src/phys.js` — orbity (Kepler, elementy J2000), symulacja lotu (RK4, adaptacyjny krok), definicje misji.
- `tools/build.js` — `node tools/build.js` → `index.html` + `version.json` (wersja z `APPVER` w `src/tpl.html`).
- `tools/solve.js` — `node tools/solve.js <nr misji 0–3>` → najtańszy start (weryfikacja przechodzenia poziomów).

## Mechanika
- Suwak: data startu (planety na prawdziwych orbitach eliptycznych, rok historycznej misji).
- Start: przeciągnięcie od Ziemi do tyłu (proca). Układ PRO/RAD względem ruchu Ziemi. Uchwyt zostaje na ekranie.
- Manewr: dotknięcie trasy → romb; uchwyt = impuls (PRO/RAD), romb = przesuwanie w czasie. 1 na misję.
- Wspólny budżet Δv. Podgląd trasy urwany po pierwszym zbliżeniu do planety (+ reveal). Duch celu w punkcie największego zbliżenia.
- Ocena: ★ cel, ★★ Δv ≤ próg 1, ★★★ Δv ≤ próg 2. Podpowiedź (optymalna trasa) → max ★★.
- Efekty: animacja manewru w locie, zdjęcie planety po sukcesie, SIGNAL LOST po porażce. (Animacja startu rakiety usunięta w v0.7.)

## Layout v0.7 (SLING_layout.ai, 412×891)
- ekran_1: misja w stylu terminala (`>`, `//`, kursor `_`); ostatnia linia = komunikaty.
- ? (MISSION DETAILS): opis misji na ekranie głównym + PODPOWIEDŹ. ≡: ustawienia (nazwa, wybór misji, GLOSSARY, UPDATE + wersja).
- Gauge (MISSION CONTROL): wskazówka = zużyte Δv/budżet; dioda zielona < 77%, pomarańczowa < 89%, czerwona powyżej.
- Pokrętła DIRECTION / POWER: precyzyjna korekta (enkoder: obrót palcem lub kółko myszy; 1° = 0,25° HDG / 0,004 km/s). Diody ENGINE (start) / MANOUVER (manewr) pokazują, co korygują.
- ekran_2: DEPARTURE BURN / MANEUVER NODE / IN FLIGHT / MANEUVER BURN / MISSION COMPLETE·SIGNAL LOST.
- MANOUVER RESET: usuwa manewr (dioda gdy manewr istnieje). SPEED: X1/X2/X4. ROCKET LAUNCH: start.
- Suwak daty + kalendarz bębnowy (DD MMM RRRR), maskowany kształtem kalendarza.
- Diody: sprite'y z warstwy `diody` (img/led_g|o|r.png). Wskazówka gauge: wektor SVG przycięty maską pola wskaźnika (jak w AI).
- v0.8: nowe rozmiary i rozłożenie z SLING_layout.ai (ekran 365×475, większe pokrętła, podświetlany ROCKET LAUNCH gdy start ustawiony). Pozycje: img/geometry.json + src/tpl.html.

## Misje
| # | Misja | Okno w grze | Prawdziwy start | Min Δv | Budżet | 2★/3★ |
|---|---|---|---|---|---|---|
| 1 | Mariner — Mars | paź 1964–sty 1965 | 28.11.1964 | 2,75 | 4,0 | 3,5/3,1 |
| 2 | Pioneer — Jowisz | sty–mar 1972 | 3.03.1972 | 7,75 | 10 | 9,2/8,4 |
| 3 | MESSENGER — Merkury | sty 2004 / sty 2005 | 3.08.2004 | 5,8 | 7,2 | 6,6/6,1 |
| 4 | Voyager — Saturn (proca Jowisz) | lip–wrz 1977 | 20.08.1977 | 8,5 | 9,6 | 9,2/8,8 |

## Uproszczenia
Orbity w jednej płaszczyźnie (bez nachylenia). Masy planet wzmocnione (Jowisz ×21, Saturn ×28, małe planety ×20–100). Ekran: kompresja radialna r^p. Planety na stałych torach (patched: planety nie wpływają na siebie).

## Dalej (propozycje)
- Wybór nazwy + sprawdzenie Play/App Store, EUIPO, domena.
- Kolejne misje: Cassini (VVEJGA), New Horizons, Juno, Rosetta, JWST (L2); cele dodatkowe (zdjęcie księżyca).
- Misja dnia, kolekcja zdjęć/atlas, ulepszenia sondy.
- Dźwięk (odliczanie, silnik), haptyka.

## v0.9 — pełny ekran i aktualizacje
- Layout skaluje się do szerokości ekranu; nadmiar wysokości wydłuża ekran główny (pas 389–391 pt tła i maski rozciągany w pionie; dolny panel przesuwany). Ekrany szersze niż proporcja projektu: skala do wysokości, wyśrodkowanie.
- ROCKET LAUNCH świeci na czerwono (warstwa LED_ON) od startu misji do powrotu do planowania.
- Ekran główny: tekst w przewijanym oknie, przyciski przypięte na dole obok siebie.
- Ustawienia → UPDATE: gra pobiera `version.json`; gdy wersja jest nowsza, pokazuje przycisk AKTUALIZUJ (przeładowanie z pominięciem cache).
- Wydanie nowej wersji: zmień `APPVER`/`APPDATE` w `src/tpl.html`, opis w `version.json` → `notes`, uruchom `node tools/build.js`, wyślij do repozytorium.
- Grafiki mają w `index.html` dopisek `?v=wersja`, żeby po aktualizacji nie brały starych z cache.

## v0.10 — lektor
- 60 kwestii Mission Control (EN, głos męski, ElevenLabs v3 / Magnific) w `voice/radio/<id>.mp3`; czyste nagrania lokalnie w `voice/clean/` (poza repo).
- Efekt radia Apollo: `tools/radio_fx.py` (pasmo 300–2800 Hz, kompresja, przester, szum, trzaski, Quindar dla CAPCOM, pogłos dla Launch Control). Wejście: `voice/raw/{neutral,emotional,launch}.mp3`.
- Zdarzenia, priorytety, warianty: `SLINGSHOOT_LEKTOR.md` i `VOEV`/`VOP` w `src/tpl.html`. Kolejka maks. 2, wyższy priorytet przerywa niższy, warianty losowane bez powtórzeń.
- ROCKET LAUNCH: „T-minus three… two… one…” (3,65 s, panel zablokowany) → start lotu → „Liftoff!”.
- Ustawienia: LEKTOR // ON/OFF (zapamiętywane w przeglądarce). Dźwięk startuje po pierwszym dotknięciu ekranu (wymóg przeglądarek).

## v0.11 — tryby korekty, zoom
- Nowy layout pokręteł: przyciski ENGINE / MANEUVER (warstwa korekta) wybierają, co korygują pokrętła; to samo robi dotknięcie punktu startu albo manewru na ekranie. Każdy tryb pamięta własne położenie pokręteł.
- Skalowanie zawsze do szerokości telefonu (tło na cały ekran, także przy pasku adresu Chrome); ekran gry zwęża się lub wydłuża w pionie.
- Mapa: dwa palce = powiększenie (1–8×) i przesuwanie, przeciągnięcie pustego miejsca = przesuwanie, podwójne dotknięcie = cały układ, kółko myszy = zoom.

## v0.12 — layout 2
- Grafika z `SLING_layout_2.ai` (`python3 tools/extract_layout2.py`): warstwa background → tło, change → aktywne elementy (joystick, START, przyciski, suwak), screen_2 → kształt ekranu.
- Ekran na całą szerokość; u góry łuk paliwa Δv (zielony/pomarańczowy/czerwony, gwiazdki = przewidywana ocena), u dołu dane manewru.
- Joystick CORRECT: lewo/prawo = HDG, góra/dół = Δv; prędkość zmiany rośnie z wychyleniem; strzałki = krok 0,5° / 0,01 km/s.
- Pod spodem: data startu, RESET (kasuje manewr), MANOUVER / ENGINE (świeci wybrany), SPEED X1/X2/X4.
- Okna informacji w stylu screen_2. Czcionka Dosis wbudowana (fonts/).

## v0.13 — panele edukacyjne
- Udany dolot: w ostatnich 2 s animacja łagodnie hamuje (stałe opóźnienie do zera).
- Opis misji: pod PLANUJ MISJĘ / PODPOWIEDŹ drugi rząd: GLOSSARY, STEROWANIE, UKŁAD.
- STEROWANIE: każda zasada z prostą zieloną grafiką (SVG) i opisem.
- UKŁAD: Słońce + 8 planet z nazwami i odległością; dotknięcie planety → powiększenie, opis i dane (średnica, rok, doba, masa, księżyce, temperatura).
- Ustawienia: UPDATE i wersja na dole.

## v0.14 — layout 3
- Grafika z `SLING_layout_3.ai` (`python3 tools/extract_layout3.py`): Layer 16 = tło, screen = owal ekranu, Layout = elementy aktywne (gałka, START, suwak, przyciski).
- Przyciski − / + przy suwaku: data ±1 dzień, przytrzymanie = powtarzanie.
- STEROWANIE: każda zasada = nazwa, animacja (SVG/SMIL, kształty i napisy jak w grze + palec), opis.

## v0.15 — layout 4
- Grafika z `SLING_layout_4.ai` (`python3 tools/extract_layout4.py`): Layer 6 = tło, screen = ekran, button = elementy aktywne.
- ENGINE / MANEUVER / RESET w kolumnie po lewej (wybrany świeci na pomarańczowo), SPEED = jeden przycisk z wartością X1/X2/X4, data nad suwakiem z −/+.
- Opis misji usunięty z panelu; podpowiedzi pojawiają się na ekranie pod wskaźnikiem paliwa.

## v0.19 — archiwum misji
- Ekran sukcesu: ARCHIWUM MISJI — historyczne zdjęcie z prawdziwej misji + opis (img/archive/<cel>.jpg; brak pliku = sekcja bez zdjęcia).
- Prawa: Mariner 4 (NASA/JPL-Caltech), Pioneer 10 (NASA/Ames), Voyager 1 (NASA/JPL) — domena publiczna w USA, wolno używać także komercyjnie; nie wolno sugerować poparcia NASA ani używać logo NASA. MESSENGER (NASA/JHUAPL/Carnegie) — bez zgody tylko niekomercyjnie, dlatego Merkury = własna rekonstrukcja (tools/gen_mercury.py).
- Zdjęcia: mars.jpg — Mariner 4, klatka 01D, 15.07.1965; jupiter.jpg — Pioneer 10, seria zdjęć z przelotu (NASA 668761main_ac73-9341); saturn.jpg — Voyager 1, PIA01969, 16.11.1980.

## v0.20 — komety
- Misja 5: Deep Impact → Tempel 1 (start 01.2005, trafienie < 0,012 AU, opt 3,08 km/s).
- Misja 6: Stardust → Wild 2 (start 1999, proca przy Ziemi; lot wprost ~7 km/s > budżet 5 km/s, opt 3,41 km/s).
- phys.js: komety (`comet:1`, bez masy), pole poziomu `gm` (nadpisanie masy, tu Ziemia 2e-4) i `esc` (grawitacja Ziemi włączona po `esc` latach od startu).
- Archiwum: img/archive/tempel1.jpg (NASA/JPL-Caltech/UMD, PIA02137), img/archive/wild2.jpg (NASA/JPL-Caltech, PIA05571).
- v0.20.1: lektor brief_tempel1, brief_wild2, fb_earth (partia `comets`: `python3 tools/radio_fx.py . comets`).

## v0.21 — grafiki ciał niebieskich
- Źródło: layout/planety.ai (warstwa `planety`) → `tools/extract_bodies.py` → img/bodies/<id>.webp (16 plików, ~200 KB).
- Mapa: Słońce, planety, komety (sprite `asteroid`); UKŁAD: miniatury + sekcja KSIĘŻYCE (Ziemia, Jowisz, Saturn, Neptun); zdjęcie sondy: sprite planety zamiast grafiki proceduralnej (komety bez zmian).
- Brak obrazka → rysowanie zastępcze (kółko / SVG).

## v0.22 — iPhone / iPad (PWA)
- Adres: https://toniefer.github.io/slingshoot/ (GitHub Pages, gałąź main, folder /).
- Instalacja: Safari → Udostępnij → Do ekranu początkowego → Dodaj. Gra startuje na pełnym ekranie z ikoną SLINGSHOOT.
- `manifest.webmanifest`, ikony `img/icon-*.png`, `sw.js` (offline; generuje `tools/build.js`, cache zależny od wersji; index.html i version.json zawsze najpierw z sieci).
- Marginesy safe-area (notch, pasek Home), blokada zoomu gestem, dźwięk mimo przełącznika wyciszenia (iOS 17+: `navigator.audioSession`).
- Czcionka Share Tech Mono lokalnie (`fonts/`), bez Google Fonts.
