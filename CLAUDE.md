# Plan wycieczki do Aten — instrukcja edycji

Cały plan jest w jednym pliku `index.html` — dane, styl i logika renderowania.
Treść planu to blok tekstowy `PLAN_DATA` parsowany przez JS na sekcje, dni i punkty harmonogramu.
Strona powstała z szablonu planu Bari 2026 (`~/Documents/bari`) — mechanika ta sama, treść ateńska.

Wycieczka: Ateny, 2–6.01.2027 (sob–śr), 3 osoby. Wylot sob 2.01 Ryanair KTW 12:35 → ATH 16:05, powrót śr 6.01 Wizz Air ATH 11:00 → KTW 12:35 (dwa osobne bilety).
Logistyka: bez auta, jedna baza w centrum — nocleg: **Parthenon Retreat, Parthenonos 10 (Makrygianni)**, zarezerwowany na Bookingu.
Szkielet: D1 przylot + Plaka · D2 Akropol, Muzeum Akropolu, Agora (pierwsza niedziela miesiąca = darmowe stanowiska) · D3 dzień pod dachem z powodu deszczu: Muzeum Narodowe (pon 8:30–15:30, wt 13:00–20:00), hala Varvakios, muzeum techniki Kotsanas, Ermou · D4 świątynia Zeusa, stadion, Ogród Narodowy, Pnyks, Filopappos, Likabettos · D5 Teofania, lot. Wycieczka za miasto (Sunion / Egina) odpadła 31.12.2026 przez prognozę — treść jest w historii gita (`e8fc352`).
Tempo: to urlop — **z mieszkania nie wychodzimy przed 8:30** (śniadanie w mieszkaniu ok. 8:00). Dzień 5: śniadanie 7:45, taksówka na lotnisko 8:30. Z lotniska w dniu 1 jadą metrem (27 € we trzech), bo taksówka/Uber ma stałą stawkę 50 €.
Strefa czasowa w kodzie: `TZ='Europe/Athens'` — **Ateny są godzinę przed Polską**. Wszystkie godziny w planie są lokalne ateńskie; wyjątek to punkty na lotnisku w Katowicach w dniu 1 (opisane jako czas polski).

## Struktura sekcji

Sekcje rozdzielone nagłówkami `###`: `META`, `JEDZENIE`, `PLAN`, `CIEKAWOSTKI`, `PRZEWODNIK`. W UI są trzy zakładki: **Plan**, **Jedzenie** i **Przewodnik**.

### META

```
title: Ateny 2027
subtitle: 2–6 stycznia, 3 osoby
updated: grudzień 2026
start: 2027-01-02        ← data DNIA 1 (nie ma dnia 0)
```

`start` steruje: odliczaniem w nagłówku, datami pogody, wschodem/zachodem słońca i trybem TERAZ (`dayDate(n)` = start + n−1).

## Jedzenie (sekcja JEDZENIE, zakładka Jedzenie)

Checklista „spróbowane" (stan w `localStorage['ateny27_food']`).

```
GRUPA :: NAZWA | OPIS | OPCJONALNY_MAP_QUERY | OPCJONALNE_LOKALE
```

- `GRUPA` — nagłówek grupy. Ikona bierze się z mapy `FOOD_MON` w JS: `'Na szybko':'skewer'` (klucz z `FOOD_ICON`). Nowa grupa bez wpisu dostanie ikonę `plate`. Wszystkie grupy mają ten sam kolor.
- `OPCJONALNE_LOKALE` — lista `Nazwa @ map query`, rozdzielana `;;` → chipy z linkiem do Google Maps.

```
Street food :: Focaccia barese | Gruba, oliwna focaccia... |  | Panificio Fiore @ Panificio Fiore Bari
```

## Części i dni (sekcja PLAN)

```
# Część 1: Bari i okolice                                   ← nagłówek części (part)
== Dzień 1 | sob 17.10 | Przylot + Bari Vecchia | Nocleg: do ustalenia   ← nagłówek dnia
Opis dnia — wolny tekst, renderowany jako intro.
- 10:30 | 🏰 Castello Normanno-Svevo | Opis. | Castello Normanno-Svevo Bari
```

- Numer dnia (`Dzień N`) = kotwica `#dN`, klucz w `DAY_IMG`, `DAY_GEO`, `DAY_CITY` i w ciekawostkach (`DN`).
- 4. pole nagłówka dnia to nocleg → link do mapy. Wyjątki (zwykły tekst): zaczyna się od `Lot` (ikona ✈️) albo zawiera `do ustalenia`.
- Części: linia `# ` jest wymagana (dni bez części nie trafiają do planu), ale **nagłówek części renderuje się tylko przy ≥2 częściach**. Obecnie jedna część, więc nagłówka nie widać.

Format punktu harmonogramu: `- CZAS | EMOJI TYTUŁ | OPIS | OPCJONALNY_MAP_QUERY | OPCJONALNY_NUMER_W_PRZEWODNIKU`
- Numer w przewodniku (piąte pole) — przycisk „Posłuchaj w przewodniku” otwierający ten punkt zakładki Przewodnik
- Map query (czwarte pole) — trafia do linku Google Maps (`maps/search/?api=1&query=...`)
- Emoji na początku tytułu to **znacznik ikony**: na stronie zastępuje je rysunek jedną kreską z tablic `EMO` (emoji → klucz) i `ICO` (rysunek SVG 24×24). Nowe emoji trzeba dopisać w `EMO`, inaczej pokaże się romb. Punkt jedzeniowy (emoji z `FOOD_EMO`) bez map query dostaje automatyczny link „restauracje <miasto>" z `DAY_CITY`.

⚠️ **Segment `🕐` musi być OSTATNIĄ rzeczą w opisie.** `fmtNote()` owija wszystko od pierwszego `🕐` do końca opisu w `<span class="hrs">` („twarde ograniczenie czasowe"). Zdanie dopisane po godzinach zostanie pomalowane jak godziny otwarcia.

```
- 11:45 | ⛪ Bazylika | ... Ramiona i kolana zakryte. 🕐 7:00–20:30. | Basilica di San Nicola Bari   ✅
- 11:45 | ⛪ Bazylika | ... 🕐 7:00–20:30. Ramiona i kolana zakryte. | Basilica di San Nicola Bari   ❌
```

Test (konsola przeglądarki) — powinien zwrócić pustą tablicę:

```js
[...document.querySelectorAll('.sr')].filter(e=>{const h=e.querySelector('.hrs');
return h&&/\.\s+[A-ZŻŹĆĄŚĘŁÓŃ]/.test(h.textContent.replace(/^🕐\s*/,''))})
.map(e=>e.dataset.tm+' '+e.querySelector('.hrs').textContent)
```

### Notki dnia (`>`)

Opis dnia to **wyłącznie narracja: max 3 zdania o tym, czym jest ten dzień**. Wszystko inne — pogoda, bilety, plan B, akcje do wykonania — to osobne notki pod opisem, jedna notka = jeden wątek.

```
> 🎫 Bilety regionalne | Bez rezerwacji miejsc. Papierowy bilet skasujcie przed wejściem.
>! 🧳 Bagaż po wymeldowaniu | Dogadajcie późny check-out albo przechowanie bagażu.
```

Format: `> EMOJI ETYKIETA | treść`
- `>!` zamiast `>` = **akcja do wykonania** — na górze listy, zawsze rozwinięta, etykieta w glinie
- Zwykła notka jest zwinięta do samej etykiety (rozwija się po dotknięciu, w druku otwarta), dlatego etykieta musi mówić, o czym jest
- Etykieta opcjonalna: bez ` | ` cała reszta linii jest treścią, a notka nie ma ikony i się nie zwija
- Emoji na początku = ikona notki; **emoji nie rozsypujemy po zdaniach** wewnątrz treści
- Segment `🕐` działa jak w punktach — musi być ostatni

**Zasady redakcyjne:**
1. Etykieta 1–4 słowa i ma nieść treść („Ostatni pociąg na lotnisko", nie samo „Uwaga").
2. Wątki-kontynuacje scalamy w jedną notkę zamiast ciągu `⚠️ … ⚠️ …`.
3. CAPS-y tylko tam, gdzie naprawdę „nie przegap". Jeśli krzyczy każdy segment, nie krzyczy żaden.
4. Notka dłuższa niż 2 zdania = sygnał, że szczegóły należą do punktu harmonogramu. W notce zostaje krótka informacja, a rozwinięcie idzie do punktu dnia („Szczegóły przy punkcie 20:15").

### Warianty dnia A/B (rozwidlenia)

Dni, które rozgrywa się na dwa sposoby (pogoda, siły, wybór celu), mają przełącznik. Wybór zapisuje się w `localStorage['ateny27_variant']` (klucz = numer dnia), `'ALL'` = pokaż oba warianty naraz z badge'ami A/B.

Deklaracja w bloku dnia, **zaraz pod linią opisu dnia**:

```
? ⚖️ Wariant dnia — kiedy i na jakiej podstawie zapada decyzja.     ← nagłówek (linia bez „ | ")
? A* | 🏠 Alberobello | Krótki opis wariantu | Kiedy go wybrać
? B | 🪨 Matera | Krótki opis wariantu | Kiedy go wybrać
```

- `*` przy kluczu = wariant domyślny (bez gwiazdki domyślny jest pierwszy)
- Klucz to jedna wielka litera (`A`, `B`, …)

Punkt należący do wariantu dostaje prefiks przed czasem:

```
- A> 10:45 | 🏠 Rione Monti | Opis... | Rione Monti Alberobello
- B> 10:15 | 🪨 Sasso Barisano | Opis... | Sasso Barisano Matera
- 20:30 | 🍽️ Kolacja w Bari | Punkt bez prefiksu = wspólny dla obu wariantów
```

**Zasady pisania rozwidleń:**
1. Punkty **wspólne** (bez prefiksu) muszą mieć czas identyczny w obu wariantach. Jeśli po rozwidleniu godzina się rozjeżdża — punkt trzeba zduplikować do obu gałęzi.
2. W źródle pisz **całą gałąź A, potem całą gałąź B**. W obrębie jednej gałęzi czasy muszą rosnąć — dzięki temu po wybraniu wariantu oś czasu jest chronologiczna.
3. Każdy wariant musi mieć wypełnione pole „kiedy go wybrać" — realne kryterium decyzji w terenie.

Dni z wariantami: obecnie żaden (mechanizm zostaje w kodzie).

⚠️ `DAY_GEO` i `DAY_CITY` mają jeden wpis na dzień i nie znają wariantów — wartości odpowiadają wariantowi domyślnemu.

## Ciekawostki (sekcja CIEKAWOSTKI)

Rozwijane detale przyczepiające się do punktów harmonogramu po dopasowaniu dnia i godziny.

```
DNUM | CZAS | IKONA | TYTUŁ | TREŚĆ
```

```
D1 | 11:45 | 🎭 | Mikołaj „wykradziony" z Myry | W 1087 r. żeglarze z Bari...
D3 | A>10:45 | ⚙️ | Kopuła bez zaprawy | Trulli stawia się z sucho układanego wapienia...
D2 | A>16:00; B>6:00 | 🎭 | ... | Ta sama ciekawostka na punkcie w obu wariantach (średnik rozdziela klucze).
```

- `DNUM` — numer dnia z prefiksem `D`
- `CZAS` — musi dokładnie zgadzać się z czasem punktu (z prefiksem wariantu, jeśli punkt go ma)
- Ikony (porządkują źródło, na stronie się nie pokazują): `💡` = praktyczna porada, `🎭` = historia/kultura, `📖` = legenda/opowieść, `⚙️` = inżynieria/architektura (Kuba jest inżynierem, syn w technikum — te wpisy mają mieć konkretne liczby i zasadę działania, a nie ogólniki „imponująca budowla")
- Treść — jeden ciągły akapit, bez łamania linii

⚠️ **Przed dodaniem ciekawostki sprawdź, co już wisi na tym punkcie** (duplikaty). Test w konsoli:

```js
(d,tm)=>D.tips.filter(t=>t.day===d&&(t.keys||[]).some(k=>k.tm===tm)).map(t=>t.icon+' '+t.ti)
```

Kilka ciekawostek na jednym punkcie jest OK — ale każda musi brać inny kąt.

**Po każdej zmianie harmonogramu** sprawdź, czy czasy ciekawostek nadal pasują do punktów. Test „osieroconych" ciekawostek — powinien zwrócić pustą tablicę:

```js
(()=>{const days={};D.parts.flatMap(p=>p.days).forEach(d=>{const m=d.lb.match(/\d+/);if(m)days[m[0]]=d});
const orphan=[];D.tips.forEach(t=>(t.keys||[]).forEach(k=>{const d=days[t.day];
if(d&&!d.sc.some(s=>s.tm===k.tm&&(s.v||'')===(k.v||'')))orphan.push('D'+t.day+' '+(k.v?k.v+'>':'')+k.tm+' :: '+t.ti)}));return orphan})()
```

## Przewodnik audio (sekcja PRZEWODNIK, zakładka Przewodnik)

Trzy miejsca z przełącznikiem nad mapą: Akropol (12 punktów), Agora (10), Narodowe Muzeum Archeologiczne (10 największych przebojów). Każde ma mapę z numerowanymi punktami; dotknięcie otwiera kartę (`<dialog id="gd">`) i od razu odtwarza nagranie `audio/pN.m4a`. Lektor przeglądarki (`speechSynthesis`) odpadł: na Androidzie użytkownika nie odpowiadał.

```
== Agora | 2 | Wstęp pod mapą            ← miejsce, numer dnia daje kolor
@ 108 | Tytuł | x,y na mapie | Gdzie stanąć
! img/g-plik.jpg | Podpis | O x,y,r albo L x1,y1,x2,y2 | autor | licencja | link
Akapit opisu.
```

- **Numery:** 1–12 Akropol, 101–110 Agora, 201–210 Muzeum. Setki wskazują miejsce (`gOf`), na ekranie widać resztę (`gNo`). Kolejność miejsc w `GPL` musi być taka jak linii `==`. Ostatnio otwarte miejsce: `ateny27_place`.
- Punkt bez akapitów pokazuje się jako „w przygotowaniu” i nie da się go otworzyć.
- Znacznik na zdjęciu w procentach jego wymiarów: `O` = kółko, `L` = prosta kreska. Może być pusty.
- **Nagrania są z ElevenLabs** (głos „Piotr - Engaging, Reassuring Storyteller”, `o2xdfKUpc1Bwq7RchZuW`, model `eleven_v4`), wstawione przez `python3 tools/elevenlabs.py wynik.json`, gdzie `wynik.json` to zapisana odpowiedź `creative_get_flow_run_status` z nowymi i zmienionymi punktami (do 20 sesji na raz). Punkty bez zmian zostają ze starym nagraniem, a gdy któregoś zmienionego brakuje, skrypt niczego nie podmienia, żeby nie mieszać głosów. 1 znak = 1 kredyt (limit planu: 37 247), `generations_count` musi być 1. Długie teksty wracają bez czasów słów, wtedy granice zdań liczy z pauz; `--proba KATALOG` sprawdza tę metodę bez zmian w aplikacji. Uwaga: `nagraj.py` nagra zmieniony punkt Zosią, więc zmianę tekstu lepiej przegenerować w ElevenLabs.
- **Wersja zapasowa, po zmianie tekstu:** `python3 tools/nagraj.py` (macOS, głos Zosia; inny głos jako argument). Nagrywa tylko zmienione punkty i wpisuje początki zdań do `GAUDIO` w `index.html`. Potem nowe pliki do `CORE` i nowa wersja `CACHE` w `sw.js`.
- `[[1687|tysiąc sześćset osiemdziesiątego siódmego]]` w akapicie: na ekranie pierwsza część, lektor czyta drugą (lata, obce nazwiska).
- **Teksty są pod lektora:** 100–250 słów (Agora i Muzeum ok. 110, niecała minuta), krótkie zdania, liczby i jednostki słownie, bez skrótów z kropką („ok.”, „m.in.”), bo kropka kończy zdanie, a czytanie idzie zdanie po zdaniu. Zaskoczenie na start, trochę architektury i techniki, na koniec ciekawostka. Fakty sprawdzać w źródłach.
- `GMAP` to obrysy i trasa z OpenStreetMap w metrach od rogu 37.97262 N, 23.72400 E (`x = (lon−23.72400)·cos(37.971°)·111320`, `y = (37.97262−lat)·110990`). Współrzędne pinezek są w tym samym układzie, ale lekko rozsunięte, żeby się nie nakładały. Agora: `GAG`, tak samo, od rogu 37.97655 N, 23.72068 E (cos 37.975°). Muzeum: `GMU`, własny uproszczony rysunek sal parteru według oficjalnego planu. Punkt 210 jest na piętrze, więc pinezka stoi przy schodach. Podpis „© autorzy OpenStreetMap” musi zostać (licencja ODbL).
- `sw.js` sam wycina fragmenty nagrań z cache (odpowiedzi 206 na `Range`), inaczej offline nie działa przewijanie, a Safari nie gra wcale. Podział na zdania w `gSent()` i w `nagraj.py` musi być identyczny.
- Karta dokłada wpis do historii (`#przewodnik-8`), więc systemowe „wstecz” ją zamyka.
- Zdjęcia `img/g-*.jpg` dopisać do `CORE` w `sw.js`. Odsłuchane: `ateny27_heard`, tempo: `ateny27_rate`.

## Tablice per dzień w JS

Przy dodaniu/usunięciu dnia albo zmianie jego bazy zaktualizuj:

- `DAY_IMG` — zdjęcie w nagłówku karty dnia: `{f:'img/...', t:'Tytuł'}`, opcjonalnie `v` (klucz wariantu — zdjęcie pokazuje się tylko przy nim, a przy „Oba” są wszystkie), `pos` (CSS `object-position`, np. `'center 22%'` — gdy w wąskim kadrze ucieka najważniejsza część zdjęcia) oraz `by`, `lic`, `u` (autor/licencja/link) — gdy są, pokazują się w lightboxie i w „Źródła zdjęć".
  - Zdjęcia pochodzą z **Wikimedia Commons** (wolne licencje, zawsze z autorem i licencją w `DAY_IMG`). Szukanie: API Commons (`generator=search`, `gsrnamespace=6`; `incategory:Quality_images` daje najlepsze ujęcia), poziome, ≥1600 px szerokości.
  - Pobieramy miniaturę 1600 px (`iiurlwidth=1600`) i przepakowujemy: `sips -s format jpeg -s formatOptions 78 --resampleWidth 1600 plik.jpg --out plik.jpg` (docelowo ~200–500 KB — plik trafia do cache offline).
  - Nazwy plików od miejsca (`img/delfy.jpg`), nie od numeru dnia — dni się przesuwają.
- `DAY_GEO` — `[lat, lon]` bazy dnia → pogoda i wschód/zachód słońca.
- `DAY_CITY` — miasto do automatycznego linku „restauracje <miasto>" przy punktach jedzeniowych.

## Pogoda godzinowa (pasek w nagłówku dnia + parasolki na osi)

Jedno zapytanie do Open-Meteo (`fetchWx()`, bez klucza, `timezone` z `TZ`) pobiera dane dzienne **i** godzinowe (`hourly=precipitation_probability,precipitation`) dla dni 1…`TRIP_DAYS`. Do `localStorage['ateny27_wx']` trafia tylko wycinek **6:00–23:00** dla daty danego dnia: `hp` (18× szansa %) i `hm` (18× mm/h). Cache 3 h, offline pokazuje ostatni pobrany stan.

⚠️ **Zmieniasz kształt zapisu w cache → podbij `WX_V`.** `fetchWx()` przerywa, gdy cache jest młodszy niż 3 h, więc bez podbicia wersji przeglądarki ze świeżym zapisem w starym formacie czekają z odświeżeniem do wygaśnięcia TTL — i wygląda to tak, jakby zmiana w ogóle nie weszła. Niezgodna wersja wymusza pobranie od razu.

- `dayWxStrip(dnum)` — pasek pod nagłówkiem dnia. Wysokość słupka = szansa opadów, ciemniejszy rdzeń = mm/h (skala do 4 mm/h). Gdy max <20% **i** max <0,2 mm → „Bez opadów w prognozie".
- Pod paskiem linijka `.wxs-out` z odczytem (szczyt dnia albo wybrana godzina — dotyk/przeciągnięcie, hover na desktopie). Obsługa delegowana na `document`, przeżywa przerysowanie przez `renderPlanTab()`. `.wxs-bars` ma `touch-action:pan-y`.
- `wxMark(dnum, tm, nextTm)` — parasolka po prawej stronie tytułu punktu: maksimum z okna do następnego punktu, przycięte do 3 h (brak następnego / czas cofnięty przy wariancie ALL → okno 2 h).
- Progi (`wxLevel`): <40% nic · 40–69% niebieskie · ≥70% albo ≥2 mm/h czerwone. Milimetry są tylko w pasku dnia i w dymku, bo na osi ściskały tytuły.
- Horyzont prognozy Open-Meteo to 16 dni — wcześniej pasków po prostu nie ma. Oba elementy mają klasę `noprint`.
- Gdy pasek się renderuje, `dayMetaLine()` pomija dzienne `☔ X%` (byłoby zdublowane).

## Wygląd — „Waza attycka": fryz i kolory dni

Zasada: **charakter niosą dwa miejsca — fryz w nagłówku i kolorowe pole tytułu dnia. Reszta jest spokojna**: bez kart, ramek, cieni i kolorowych emoji. (Wersja bez koloru była dla użytkownika za nudna, wersja z ozdobami wszędzie — za ciężka.) Zanim coś dodasz, sprawdź, czy nie wystarczy odstęp albo cienka linia `--line`.

- **Fryz:** `#frieze` nad meandrem, figury z tablicy `FIG` (sylwetki SVG stojące na linii y=100; klasy `F`/`FL` = figura, `C`/`CL` = nacięcia w kolorze tła, `E`/`P` = oko). Tryb jasny jest czarnofigurowy (czarne na glinie), ciemny czerwonofigurowy (glina na czerni). Meander tylko tutaj.
- **Pole dnia** (`.dh`): kolor z klasy `.d-N` (`--dc` pole, `--di` litera i figura, `--clay-ink` ikony i akcenty w tekście tego dnia, osobno dla `html.dark`), figury z `DAY_FIG`. Sowa potrzebuje osobnych kolorów oczu (`--eye`, `--pup`) — jednokolorowa wygląda dziwnie, dlatego D1 ma gliniane figury. D1 wino, D2 glina, D3 oliwka, D4 ochra, D5 czerń. Nowy dzień = nowa klasa `.d-N` i wpis w `DAY_FIG`.
- **Fonty:** Noto Serif Display 400 tylko w dużych rozmiarach (tytuł, tytuły dni, grupy jedzenia, warianty, numery dni) — w małym stopniu cienkie kreski znikają. Reszta to Commissioner 400/500.
- **Kolory:** `--bg` ciepły kamień `#ece2d8` (szaro-beżowy pod brązy; nie idziemy w żółty krem), `--clay` glina na zaznaczenia, `--clay-ink` akcent tekstu i ikon (w dniach nadpisany kolorem dnia), `--olive` tylko odhaczone jedzenie, `--rain` niebieski tylko deszcz, `--red` tylko ulewa. Tryb ciemny nadpisuje tokeny w `html.dark` (czarna glazura).
- **Nagłówek:** tytuł „Ateny" i greka z rokiem wpisane w HTML, podtytuł z META i odliczanie. `theme-color` = kolor nagłówka (glina / czerń). Dolna belka Androida w zainstalowanej aplikacji bierze kolor z `theme_color` w manifeście (nowsze Androidy mogą pokazywać `background_color`), a manifest jest zapisany w instalacji — po zmianie odświeża się dopiero po aktualizacji przez Chrome albo ponownej instalacji. Dlatego `sw.js` podaje manifest z sieci, nie z cache.
- **Nawigacja dni** (`.day-nav`): dzień tygodnia i data z nagłówka dnia; każdy dzień ma pasek w swoim kolorze, `spyDays()` wypełnia dzień widoczny na ekranie, `.today` podkreśla dzisiejszy.
- **Oś dnia:** ikona punktu siedzi na cienkiej linii (`.si`), obok godzina i tytuł, opis pod spodem na pełną szerokość.
- **Ciekawostki i notki:** wiersz z plusem (`.pm`), bez tła i obwódek.
- **Telefon:** zdjęcia dni na całą szerokość ekranu; od 700 px w kolumnie 760 px.
- Ikony zakładek: inline SVG 24×24, obrys `currentColor`. Jedzenie to lód w rożku.
- Przy druku `@media print` przełącza tokeny na czerń i biel.
- Ikona aplikacji `icon.svg` = sowa Ateny z bliska (czarna sowa na glinie, kremowe oczy), ta sama sowa stoi we fryzie (`FIG.owl`). PNG (`icon-192`, `icon-512`, `apple-touch-icon` 180) renderowane z niej headless Chrome + `sips`. `icon-maskable-512.png` to ta sama sowa w skali 0,84 od dolnej krawędzi, żeby okrągła maska Androida nie ucięła uszu.

## Pozostałe funkcje

- **Tryb TERAZ** (`updateNowMode`) — w trakcie wycieczki przy tytule dnia pojawia się „dziś”, bieżący punkt dostaje tło `--tint` i ikonę w glinianym kole, minione punkty bledną, a w rogu jest pigułka „Teraz” z bieżącym i następnym punktem. Przy starcie strona przewija do bieżącego punktu (przed pierwszym punktem — do początku dnia).
- **Podgląd dowolnego momentu:** `index.html?now=2027-01-03T10:50` w adresie (albo `window.__testNow='…';renderPlanTab()` w konsoli).
- **Odliczanie** w nagłówku (`cdHead`); **3× klik w odliczanie** → easter egg z psem (`img/dog.png`).
- **Motyw** jasny/ciemny (`ateny27_theme`), **druk/PDF** (rozwija ciekawostki i notki na czas wydruku).
- Wszystkie klucze `localStorage` mają prefiks `ateny27_` — strona żyje na tym samym originie (`github.io`) co plany Japonii (`jp26_*`) i Bari (`bari26_*`), więc prefiksów nie wolno mieszać.

## Git i deploy

Repo `jakubkapusta/ateny2027`, gałąź `main`, remote po SSH. GitHub Pages deployuje się przez GitHub Actions (`.github/workflows/pages.yml`) przy każdym pushu.

**Nie pushuj po każdej zmianie.** Commituj lokalnie, a push rób dopiero, gdy użytkownik o to poprosi — seria pushów throttluje deploy Pages.

## Service worker (`sw.js`) — cache offline

`sw.js` cache'uje statyczne pliki do trybu offline. Tablica `CORE` musi zawierać dokładnie te pliki, które istnieją — `cache.addAll()` w evencie `install` failuje w całości, jeśli choćby jeden URL zwróci 404.

`activate` usuwa tylko cache z prefiksem `ateny2027-` — cache innych stron z tego samego originu zostają nietknięte. Nie zmieniaj tego na „usuń wszystko poza bieżącym".

**Zawsze gdy dodajesz/usuwasz/zmieniasz nazwę pliku w `img/` (albo innego pliku z `CORE`):**
1. Zaktualizuj listę `CORE` w `sw.js` tak, żeby 1:1 zgadzała się z plikami w repo i referencjami w `DAY_IMG` i sekcji `PRZEWODNIK` w `index.html`.
2. Podbij wersję `CACHE` (`ateny2027-v1` → `v2`) — inaczej przeglądarki z zainstalowanym service workerem nie zobaczą zmiany.

Szybka weryfikacja przed commitem:
```bash
grep -oE "img/[^']+" sw.js | sort -u
ls img/ | sed 's|^|img/|' | sort
# obie listy powinny być identyczne
```

## Checklist po zmianie planu dnia

1. Zaktualizuj harmonogram dnia (punkty `- CZAS | ...`)
2. Sprawdź i popraw czasy ciekawostek (`DNUM | CZAS`) — usuń nieaktualne, dodaj nowe
3. Jeśli zmieniła się baza dnia — `DAY_GEO`, `DAY_CITY`, ewentualnie `DAY_IMG` (+ `sw.js`)
