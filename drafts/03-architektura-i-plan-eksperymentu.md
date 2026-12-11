# Zadanie 3: Architektura projektu i plan eksperymentu

## A. Operacjonalizacja pytań badawczych

Pytania, hipotezy i baseline'y są zdefiniowane w dokumencie 01 (sekcje B–E). Ta sekcja przekłada je na zmienne, metryki i porównania.

**Co jest testowane.** Czy prognoza tempa formatu z modelu opartego na cechach kart ma mniejszy błąd niż prognozy, które nie wymagają modelu (B0, B1). W drugim kroku sprawdzane jest, czy oceny ekspertów ten błąd dodatkowo zmniejszają.

**Zmienne eksperymentu**

| Zmienna | Definicja operacyjna | Źródło |
|---|---|---|
| Jednostka obserwacji | para (dodatek s, para kolorów p), do 10 na dodatek | 17Lands |
| Y<sub>s,p</sub> | średnia `num_turns` z gier, w których `main_colors` = p, filtr `event_type` = Premier Draft; para pomijana poniżej 1000 gier | 17Lands game data |
| Y<sub>s</sub> (tempo formatu) | nieważona średnia Y<sub>s,p</sub> po parach dodatku, ten sam wzór dla prognozy i dla wartości zmierzonej | dok. 01, sekcja B |
| X<sub>s,p</sub> | wektor cech puli kart pary (krzywa many, stworzenia, słowa kluczowe, usuwanie, signpost) | Scryfall |
| X<sub>ekspert</sub> | zagregowane oceny Draftsim ze snapshotu sprzed premiery | Internet Archive |
| Zmienna sterowana | wariant modelu: B0, B1, model klasyczny, model docelowy, model docelowy + X<sub>ekspert</sub> | — |

**Hipoteza → dowód empiryczny**

| Hipoteza | Metryka | Dowód potwierdzający | Warunki porównania |
|---|---|---|---|
| H1 (RQ1) | MAE Y<sub>s</sub> [tury] | MAE modelu ≤ 0,85 × MAE lepszego z B0/B1 **oraz** p < 0,05 w jednostronnym teście Wilcoxona na błędach bezwzględnych par (model, baseline) dla 35 dodatków | LOSO, te same podziały i ta sama definicja Y dla wszystkich modeli |
| H2 (RQ2) | MAE Y<sub>s</sub> [tury] | spadek MAE o ≥ 5% po dodaniu X<sub>ekspert</sub>, ten sam test na 18 dodatkach | oba warianty uczone i oceniane na tym samym podzbiorze 18 dodatków |

Metryki pomocnicze (MAE par, RMSE, Spearman w obrębie dodatku) opisują wynik, ale nie rozstrzygają hipotez. Progi zostaną zamrożone przed treningiem modeli.

**Luka → strategia porównania**

| Element luki (dok. 01, sekcja A) | Porównanie, które ją adresuje |
|---|---|
| Brak ilościowej prognozy tempa przed premierą | model vs B0: czy zawartość dodatku w ogóle niesie informację o tempie |
| Gracze oceniają format „na oko” z listy kart | model vs B1: czy pełny opis kart daje więcej niż jedna oczywista statystyka |
| Eksperci oceniają karty pojedynczo | model vs model + X<sub>ekspert</sub>: czy ich wiedza uzupełnia cechy kart |
| Prognoza ma działać na nowych dodatkach | test czasowy (4 najnowsze dodatki) i prognoza prospektywna jako studium przypadku |

Hipoteza jest odrzucana, jeśli model nie spełnia progu lub różnica nie jest istotna. Taki wynik też odpowiada na RQ1 i zostanie opisany.
