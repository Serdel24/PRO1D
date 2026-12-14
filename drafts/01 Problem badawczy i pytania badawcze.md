# Zadanie 1: Definicja problemu badawczego i pytań badawczych

**Temat pracy:** Wykorzystanie metod uczenia maszynowego do przewidywania tempa rozgrywki w formatach limited w grze Magic: The Gathering.

Praca sprawdza, czy na podstawie kart znanych przed premierą dodatku da się przewidzieć średnią długość gry w nowym formacie, mierzoną liczbą tur. Sprawdza też, czy przedpremierowe oceny ekspertów poprawiają taką prognozę.

## A. Kontekst i motywacja

Tempo formatu limited jest znane dopiero po premierze dodatku, a decyzje graczy zależą od niego od pierwszego dnia. W formacie limited (draft i sealed) gracze budują talie z kart losowanych z boosterów jednego dodatku. Każdy dodatek, liczący zwykle 250–300 kart, tworzy więc nowy format, a na platformie MTG Arena co roku pojawia się kilka takich formatów.

W limited gra się o nagrody, od wirtualnej waluty po pudełka paczek kolekcjonerskich w turniejach Arena Direct, więc trafna ocena formatu ma realną wartość.

Tempo formatu to typowa długość gry mierzona liczbą tur. Od niego zależy wartość tanich stworzeń względem drogich kart, decyzja, czy zatrzymać wylosowaną rękę, czy wymienić ją na nową, mniejszą (tzw. mulligan). Tempo różni się też między archetypami w obrębie jednego dodatku.

**Luka.** Dane empiryczne o tempie (np. z serwisu 17lands) pojawiają się dopiero po rozegraniu tysięcy gier. Przed premierą gracze opierają się na recenzjach ekspertów, które oceniają pojedyncze karty w oderwaniu od reszty i w niespójnych skalach. W efekcie przed premierą gracze nie dysponują ilościową prognozą tempa formatu.

**Dlaczego problem nie jest trywialny:**

- **Niedobór danych.** Mimo milionów rozegranych gier formatów z danymi jest tylko 35, więc obserwacji na poziomie dodatku jest bardzo mało.

- **Reprezentacja wejścia.** Wejściem jest zbiór kart o różnej liczebności, opisanych atrybutami (koszt many, siła, wytrzymałość, typ, rzadkość, słowa kluczowe) i tekstem zasad. Trzeba go zagregować do wektora cech o stałym wymiarze, a część informacji ważnych dla tempa, np. efekty usuwające stworzenia, jest zapisana wyłącznie w tekście.

- **Zmienna semantyka archetypów.** Para niebiesko-czerwona bywa w jednym dodatku kontrolą opartą na czarach, a w innym agresywną talią artefaktów. Etykieta koloru nie niesie więc informacji o strategii.

- **Zależność od kontekstu gry.** Długość gry wynika z interakcji obu talii oraz z umiejętności graczy.

- **Ryzyko przecieku danych.** Listy ocen ekspertów są poprawiane po premierze na podstawie tych samych danych, z których liczona jest zmienna celu.

- **Wymóg interpretowalności.** Dla gracza i projektanta formatu wartościowa jest nie tylko prognoza, lecz także wskazanie cech kart, które decydują o tempie.

## B. Formalne sformułowanie problemu

**Celem pracy jest zaprojektowanie i ewaluacja modelu regresyjnego, który na podstawie cech kart dodatku znanych przed premierą (X) przewiduje średnią liczbę tur w grach formatu limited tego dodatku (Y), przy ograniczeniach wynikających z małej liczby dodatków i dostępności danych (Z),** **minimalizując średni błąd bezwzględny w turach (M).**

**Obserwacja i wejście (X).** Dodatków z danymi jest tylko 35, dlatego model uczy się na obserwacjach dodatek × para kolorów (s, p), czyli do 10 na dodatek. Daje to do 350 przykładów i pozwala uwzględnić różnice tempa między archetypami. Wejściem jest wektor cech wyliczony z puli kart C(s, p). Pula obejmuje karty jednokolorowe obu kolorów pary, złote karty tej pary i karty bezbarwne, ważone częstością występowania w boosterze.

Dane o kartach pochodzą ze Scryfall: koszt many, typ, siła i wytrzymałość, rzadkość, tekst zasad, słowa kluczowe oraz tagi funkcji kart (Scryfall Tagger), o ile są dostępne przed premierą. Cechy obejmują krzywą many, statystyki stworzeń, słowa kluczowe (np. flying, haste), liczbę i koszt kart usuwających oraz tekst złotej karty uncommon („signpost”), która opisuje strategię pary. Kolor pary nie jest cechą modelu. W wariancie rozszerzonym dochodzą przedpremierowe oceny kart z serwisu Draftsim.

**Wyjście (Y).** Model przewiduje średnią liczbę tur w grach talii o głównych kolorach p w dodatku s (dane 17lands, Premier Draft). Prognozą dla całego formatu jest średnia z prognoz dla wszystkich par dodatku:

$$\widehat{T}_{s} = \frac{1}{\left| P_{s} \right|} \sum_{p \in P_{s}} \widehat{T}_{s,p}$$

Rzeczywiste tempo formatu liczy się tym samym wzorem z wartości zmierzonych. Średnia bez wag sprawia, że prognoza nie zależy od popularności archetypów, nieznanej przed premierą. Pomijane są pary z liczbą gier poniżej progu (wstępnie 1000). Średnia liczba tur ze wszystkich gier dodatku, bez podziału na pary kolorów, opisuje inną wielkość, czyli rzeczywiste tempo rozegranych partii, dlatego służy tylko jako metryka pomocnicza (sanity check). Etykieta Y, baseline'y i metryka błędu liczą tę samą średnią po parach.

**Ograniczenia (Z).** Model korzysta wyłącznie z informacji dostępnych przed premierą. Ewaluacja odbywa się metodą leave-one-set-out, a obliczenia mieszczą się w zasobach Google Colab. Dodatki, których archetypy nie opierają się na parach kolorów, są wykluczane i opisane jako ograniczenie pracy.

**Metryka (M).** Średni błąd bezwzględny (MAE) prognozy średniej liczby tur formatu, wyrażony w turach. Wybór metryki i progi sukcesu uzasadnia sekcja E.

## C. Pytania badawcze

Główne pytanie brzmi: czy zawartość dodatku pozwala przewidzieć średnią długość gry w formacie lepiej niż średnia historyczna i prosta reguła oparta na jednej statystyce opisującej zawartość dodatku?

- **RQ1.** Czy model oparty na cechach kart znanych przed premierą przewiduje średnią liczbę tur w formacie z istotnie mniejszym MAE niż średnia historyczna (B0) i heurystyka oparta na udziale tanich stworzeń wśród commonów (B1) (walidacja leave-one-set-out)?

- **RQ2.** Czy dodanie przedpremierowych ocen ekspertów zmniejsza MAE względem modelu opartego wyłącznie na cechach kart, przy porównaniu na tym samym podzbiorze dodatków?

Pytania wynikają wprost z sekcji B. RQ1 sprawdza, czy X niesie informację o Y ponad to, co wynika z jednej prostej cechy. RQ2 ocenia wartość dodatkowego źródła danych.

## D. Hipotezy

- **H1 (do RQ1).** Najlepszy model oparty na cechach kart osiąga MAE prognozy średniej liczby tur formatu niższe o co najmniej 15% od lepszego z baseline'ów B0 i B1 (sekcja E). Różnica jest istotna w jednostronnym teście Wilcoxona dla par, porównującym błędy modelu i baseline'u na poziomie dodatku (35 dodatków, α = 0,05).

- **H2 (do RQ2).** Dodanie przedpremierowych ocen Draftsim obniża MAE o co najmniej 5% względem modelu bez ocen. Test obejmuje podzbiór 18 dodatków, dla których takie oceny są dostępne.

Progi 15% i 5% są wstępne. Zostaną ostatecznie ustalone po analizie zmienności zmiennej celu, ale przed treningiem modeli, aby nie dopasowywać progu do wyniku.

## E. Kryteria sukcesu i ramy ewaluacji

Minimalnym kryterium sukcesu jest model, który w walidacji leave-one-set-out ma MAE niższe od obu baseline'ów; kryterium docelowym jest spełnienie H1.

| Metryka                                  | Rola       | Uzasadnienie                                                                                                                                |
|------------------------------------------|------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| MAE średniej liczby tur formatu \[tury\] | główna     | Odpowiada wprost na cel pracy; interpretowalna w turach i mniej wrażliwa niż RMSE na wartości odstające, co ma znaczenie przy 35 dodatkach. |
| MAE dla par kolorów \[tury\]             | pomocnicza | Pokazuje, jak dokładnie model odtwarza tempo archetypów, z których składa się prognoza formatu.                                             |
| RMSE \[tury\]                            | pomocnicza | Pokazuje, czy model popełnia pojedyncze duże błędy.                                                                                         |
| Korelacja Spearmana w obrębie dodatku    | pomocnicza | Mierzy, czy model poprawnie porządkuje archetypy od najszybszego do najwolniejszego; uśredniana po dodatkach.                               |

**Baseline'y:**

- **B0:** średnia tempa formatu Y (średnia po parach, jak w sekcji B) ze wszystkich dodatków treningowych, ta sama dla każdego nowego dodatku.

- **B1:** heurystyka jednej cechy. Prosta regresja liniowa średniej liczby tur formatu względem udziału commonowych stworzeń o koszcie many 1 lub 2 (liczba takich kart podzielona przez liczbę wszystkich commonów dodatku), dopasowywana w każdej iteracji leave-one-set-out na dodatkach treningowych. Cecha została wybrana z góry na podstawie wiedzy domenowej, a nie po sprawdzeniu jej korelacji z tempem. Sprawdza, czy pełny model daje coś ponad prostą regułę, którą gracz oceni na oko po przejrzeniu listy kart.

**Procedura walidacji:**

1.  Leave-one-set-out: 35 iteracji, w każdej wszystkie pary z jednego dodatku tworzą zbiór testowy. Chroni to przed przeciekiem przez karty wspólne dla kilku par.

2.  Strojenie hiperparametrów wyłącznie na zbiorze treningowym, w zagnieżdżonej walidacji z podziałem po dodatkach.

3.  Test czasowy: trening na starszych dodatkach, test na 4 najnowszych, co odpowiada realnemu użyciu modelu.

4.  Prognoza prospektywna dla dodatku wydanego w trakcie pracy, zapisana przed premierą i porównana z danymi 17lands (studium przypadku, poza testem hipotez).

Aby wyjaśnić prognozy, wkład poszczególnych cech oceni metoda SHAP, a znaczenie całych grup cech (krzywa many, stworzenia, słowa kluczowe, usuwanie, signpost) zostanie zmierzone ablacją, czyli porównaniem MAE modeli trenowanych bez danej grupy.

## F. Wykonalność i zakres

**Dostępność danych:**

- **[17lands](https://www.17lands.com/public_datasets):** publiczne dane gier (Premier Draft) dla 35 dodatków.

- **[Scryfall](https://scryfall.com/docs/api):** pełne dane o kartach przez darmowe API.

- **Oceny ekspertów:** przedpremierowe snapshoty stron [Draftsim](https://draftsim.com/ratings.php) w [Internet Archive](https://web.archive.org/) istnieją dla 18 z 35 dodatków (sprawdzone własnym skryptem).

**Zasoby obliczeniowe.** Najcięższym krokiem jest jednorazowa agregacja plików gier do średnich dla par kolorów. Same modele działają na kilkuset wierszach, więc wystarczy Google Colab lub laptop.

**Wymagane kompetencje.** Python (pandas lub Polars, scikit-learn, LightGBM, SHAP), podstawy przetwarzania tekstu (wyrażenia regularne, opcjonalnie embeddingi zdań), walidacja modeli na danych grupowanych oraz znajomość zasad gry.

**Ryzyka:**

| Ryzyko                                                                               | Skutek                                      | Sposób ograniczenia                                                                |
|--------------------------------------------------------------------------------------|---------------------------------------------|------------------------------------------------------------------------------------|
| Mała liczba obserwacji (≤ 350)                                                       | Przeuczenie, niestabilne wyniki             | Proste i regularyzowane modele, LOSO, przedziały ufności z bootstrapu              |
| Oceny ekspertów poprawiane po premierze                                              | Zawyżony wynik w RQ2                        | Tylko snapshoty sprzed premiery, sprawdzone pod kątem kompletności                 |
| Populacja 17lands (użytkownicy aplikacji rejestrującej gry, gracze powyżej średniej) | Ograniczona możliwość uogólnienia           | Wnioski formułowane dla tej populacji i opisane jako ograniczenie                  |
| Niejasna definicja liczby tur w danych 17lands                                       | Błędna interpretacja zmiennej celu          | Weryfikacja definicji kolumny przed analizą                                        |
| Pula kart pary tylko przybliża rzeczywiste talie                                     | Szum w cechach                              | Ważenie częstością w boosterze, opcjonalnie ocenami ekspertów                      |
| Niepełne tagi funkcji kart (Scryfall Tagger) przed premierą                          | Inne cechy przy prognozie niż przy treningu | Pomiar pokrycia tagami przed premierą; przy brakach cechy z reguł na tekście zasad |

- **Poza zakresem:** symulacja draftu i rozgrywki, mecze do dwóch wygranych (Bo3), dodatki trójkolorowe.

- **Możliwe rozszerzenia:** przewidywanie odsetka zwycięstw gracza rozpoczynającego grę oraz format sealed, który przetwarza się tak samo, tylko na innych danych z 17lands.
