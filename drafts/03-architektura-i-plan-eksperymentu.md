# Zadanie 3: Architektura projektu i plan eksperymentu

**Temat pracy:** Wykorzystanie metod uczenia maszynowego do przewidywania tempa rozgrywki w formatach limited w grze Magic: The Gathering.

## A. Operacjonalizacja pytań badawczych

**Co jest testowane.** Sprawdzamy, czy prognoza tempa formatu z modelu opartego na cechach kart ma mniejszy błąd niż dwa proste punkty odniesienia: średnia historyczna (B0) i regresja liniowa na jednej cesze wybranej z góry (B1). W drugim kroku sprawdzamy, czy oceny ekspertów dodatkowo zmniejszają ten błąd.

**Zmienne eksperymentu**

| Zmienna | Definicja | Źródło |
| --- | --- | --- |
| (s,p) | para (dodatek s, para kolorów p), do 10 na dodatek | 17Lands game data |
| Y(s,p) | średnia `num_turns` z gier, w których `main_colors` = p, przy filtrze `event_type` = Premier Draft; pary z mniej niż 1000 gier są pomijane | 17Lands game data |
| Y(s), tempo formatu | nieważona średnia Y(s,p) po parach dodatku, liczona tym samym wzorem dla prognozy, dla wartości zmierzonej i dla baseline'ów B0/B1; średnia liczba tur ze wszystkich gier dodatku jest tylko metryką pomocniczą (sekcja E) | średnia z Y(s,p) |
| X(s,p) | wektor cech puli kart pary (krzywa many, stworzenia, słowa kluczowe, removal, signpost) | Scryfall |
| X(ekspert) | zagregowane oceny Draftsim ze snapshotu sprzed premiery | Internet Archive |
| Zmienna sterowana | wariant modelu: B0, B1, model klasyczny, model docelowy, model docelowy + X(ekspert) | — |

**Hipoteza → dowód empiryczny**

| Hipoteza | Metryka | Dowód potwierdzający | Warunki porównania |
| --- | --- | --- | --- |
| H1 (RQ1) | MAE Y(s) \[tury\] | MAE modelu ≤ 0,85 × MAE lepszego z B0/B1 **oraz** p < 0,05 w jednostronnym teście Wilcoxona dla par błędów bezwzględnych (model, baseline) na wszystkich dodatkach w analizie | leave-one-set-out, te same podziały i ta sama definicja Y dla wszystkich modeli |
| H2 (RQ2) | MAE Y(s) \[tury\] | spadek MAE o ≥ 5% po dodaniu X(ekspert), ten sam test na 18 dodatkach | oba warianty uczone i oceniane na tym samym podzbiorze 18 dodatków |

Metryki pomocnicze (MAE par, RMSE, korelacja Spearmana - hierarchia archetypow wg tempa w obrębie dodatku) opisują wynik, ale nie rozstrzygają hipotez. Progi 15% i 5% są wstępne; procedurę ich ostatecznego ustalenia przed treningiem modeli opisuje sekcja E.

**Luka → strategia porównania**

| Luka | Strategia porównania |
| --- | --- |
| Nikt nie prognozuje własności całego formatu, np. tempa, z informacji dostępnych przed premierą | model vs B0: czy po samej zawartości dodatku da się wywnioskować jego tempo; model vs B1: czy pełny opis kart daje więcej niż jedna cecha wybrana z góry, bo w literaturze proste heurystyki bywają prawie tak dobre jak modele; oba porównania w leave-one-set-out, więc każdy dodatek testowy jest „nowy”; do tego test czasowy i prognoza prospektywna |
| Nie wiadomo, czy przedpremierowe oceny ekspertów wnoszą coś ponad cechy kart | model vs model + oceny ekspertów, na tym samym podzbiorze dodatków |
| Nie wiadomo, które własności kart decydują o własnościach formatu | ablacja: pełny model vs model bez danej grupy cech |

## B. Opis i uzasadnienie zbioru danych

Analiza łączy trzy źródła: 17Lands dostarcza zmienną celu, Scryfall cechy kart, a Draftsim oceny ekspertów do RQ2. Lista dodatków i reguły ich wyboru są w dokumencie [Dodatki w analizie](dodatki-w-analizie.md).

**Źródła danych**

| Źródło | Rola | Dostęp | Struktura | Rozmiar |
| --- | --- | --- | --- | --- |
| 17Lands, game data (Premier Draft) | Y | publiczne pliki CSV.gz, osobny plik na dodatek, bez rejestracji | wiersz = jedna gra z perspektywy użytkownika 17Lands; kolumny opisu gry (`expansion`, `event_type`, `draft_id`, `draft_time`, `rank`, `main_colors`, `splash_colors`, `on_play`, `num_turns`, `won`) i kolumny kart talii (na każdą kartę z kilkuset kilka wariantów 0/1, czy grana w decku, czy dobrana w trakcie gry itd.) | setki tysięcy gier na dodatek, np. LCI: ok. 824 tys. gier i 1475 kolumn |
| Scryfall | X | darmowe API i dzienne pliki bulk | obiekt JSON na kartę: koszt many, typ, siła, wytrzymałość, rzadkość, kolory, słowa kluczowe, tekst zasad, informacja o obecności w boosterach | ok. 250–300 kart na dodatek |
| Draftsim, archiwum Internet Archive | X(ekspert) | snapshoty strony z ocenami sprzed premiery | jedna ocena liczbowa na kartę | snapshoty dla dodatków dla których można odzyskać oceny ekspertów sprzed premiery |

**Zbiór do modelowania.** Po agregacji obserwacją jest para (dodatek, para kolorów): do 10 obserwacji na dodatek, pogrupowanych po dodatkach. Zmienna celu jest ciągła, więc zadanie to regresja i nie ma klas. Cechy tworzą pięć grup (krzywa many, stworzenia, słowa kluczowe, removal, signpost), a ich liczbę ustala sekcja C. Oceny ekspertów istnieją tylko dla części dodatków, dlatego RQ2 korzysta z osobnego podzbioru.

**Przygotowanie danych**

1. 17Lands: filtr `event_type` = PremierDraft i `main_colors` = para z P(s); splash nie wyklucza gry.
2. Agregacja do średniej `num_turns` i liczby gier na parę; pary poniżej 1000 gier są pomijane.
3. Scryfall: karty występujące w boosterach dodatku; pula pary jak w dok. 01, ważona częstością w boosterze, osobno dla Draft Boosterów i Play Boosterów (od MKM); dodatkowe arkusze (np. Mystical Archive) z rzeczywistą wagą.
4. Draftsim: dopasowanie ocen do kart po nazwie, agregacja do puli pary.
5. Połączenie tabel po kluczu (dodatek, para).

**Ograniczenia i obciążenia**

- **Populacja 17Lands:** użytkownicy aplikacji rejestrującej gry, grający lepiej od przeciętnego gracza. Wnioski dotyczą konkretnie tej populacji.
- **Tylko Premier Draft:** pojedyncze gry na MTG Arena; tempo w meczach do dwóch wygranych lub w wersji papierowej może być inne.
- **Zmiana tempa w czasie życia formatu:** gracze uczą się formatu, a Y uśrednia cały okres. Kolumna `draft_time` może być użyta, żeby zobaczyć, czy Y z pierwszych tygodni różni się od średniej.
- **Zmiana składu boosterów od MKM:** Trzeba uwzględnić zmianę częstości występowania kart od tego dodatku
- **Mała liczba grup:** około 30 dodatków, w tym tylko 5 z pięcioma wspieranymi parami. Przy nowych dodatkach z 5 parami wyniki mogą być słabe.
- **Niepełne pokrycie historycznych snapshotow z ocenami:** Tylko dla niektorych dodatkow jest snapshot z ocenami eskpertów.

**Licencje i odtwarzalność**

- **17Lands:** dane publiczne; Licencjonowane pod [Deed - Attribution 4.0 International - Creative Commons](https://creativecommons.org/licenses/by/4.0/)
- **Scryfall:** dane udostępniane bezpłatnie m.in. do badań, w ramach Fan Content Policy Wizards of the Coast; limit ok. 10 zapytań na sekundę, zakaz udostępniania danych odpłatnie ([dokumentacja API](https://scryfall.com/docs/api)).
- **Draftsim:** oceny są własnością Draftsim; Do repozytorium planuję wrzucać tylko cechy wyliczone z ocen i listę adresów snapshotów, bez samych ocen.
- Surowe dane są poza repozytorium i pobiera je skrypt. Dla każdego pliku zapisywana jest data pobrania.

**Uzasadnienie wyboru.** 17Lands to jedyne publiczne źródło danych o pojedynczych grach z liczbą tur dla wielu dodatków, w jednym schemacie, więc Y jest liczone tak samo dla każdego dodatku. Scryfall zawiera pełne i ustrukturyzowane dane kart, dostępne już w okresie zapowiedzi, co pozwala zrobić prognozę przed premierą. Draftsim daje oceny w jednej skali liczbowej, a archiwalne snapshoty gwarantują, że to oceny sprzed premiery, bez przecieku danych z gier.

## C. Architektura potoku eksperymentu

Potok składa się z sześciu modułów. Wszystkie modele przechodzą przez te same moduły, te same podziały i te same metryki, a eksperymenty różnią się tylko konfiguracją: wyborem modelu, zestawu cech i podzbioru dodatków.

![Potok eksperymentu: 6 modułów, pętla zewnętrzna i wewnętrzna](img/03-potok-eksperymentu.png)

Moduły nad pętlą zewnętrzną są liczone raz dla całego zbioru, bo niczego nie dopasowują do zmiennej celu. Wszystko, co się dopasowuje, działa wewnątrz pętli leave-one-set-out.

**Moduły**

| Moduł | Wejście | Wyjście | Katalog kodu |
| --- | --- | --- | --- |
| Dane | lista dodatków, adresy plików | surowe pliki z datą pobrania | `src/data` |
| Przygotowanie | surowe pliki | tabela Y(s,p) z liczbą gier; tabela kart z wagami częstości | `src/data` |
| Inżynieria cech | tabela kart | tabela X(s,p) z cechami przypisanymi do grup | `src/features` |
| Model | X, Y, konfiguracja eksperymentu | prognozy Y(s,p) dla dodatku testowego | `src/modeling` |
| Ewaluacja | prognozy | tempo formatu, błędy na dodatek, metryki | `src/evaluation` |
| Porównanie | błędy wszystkich modeli | testy hipotez, ablacja, warianty | `src/evaluation` |

Każdy moduł zapisuje wynik do pliku, a następny czyta tylko ten plik. Dzięki temu zmiana w jednym module wymaga ponownego uruchomienia tylko jego i modułów po nim.

**Elementy stałe i zmienne**

| Element | Stały / zmienny | Ustalenie |
| --- | --- | --- |
| Lista dodatków i reguły wyboru | stały | dokument „Dodatki w analizie” |
| Definicja Y(s,p) i tempa formatu | stały | sekcja A |
| Tabela kart, wagi i reguły regex | stały | zamrożone przed treningiem modeli |
| Podziały leave-one-set-out | stały | te same iteracje, po jednej na każdy dodatek, dla każdego modelu |
| Procedura strojenia, metryki, random seed | stały | sekcja E |
| Model | zmienny | B0, B1, model klasyczny, model docelowy (sekcja D) |
| Zestaw cech | zmienny | pełny; bez jednej grupy (ablacja); z ocenami ekspertów (RQ2) |
| Podzbiór dodatków | zmienny | wszystkie dodatki (analiza główna); bez HBG, SIR, PIO, MH3 (wyjaśnienie w dok. „Dodatki w analizie”); podzbiór z ocenami Draftsim; test czasowy |
| Hiperparametry | zmienny | wybierane w strojeniu, osobno w każdej iteracji |

**Zapobieganie przeciekowi danych**

1. Cechy X pochodzą wyłącznie z informacji sprzed premiery: atrybutów i tekstu kart ze Scryfall oraz snapshotów Draftsim z datą wcześniejszą niż premiera. Z 17Lands pochodzi tylko zmienna celu Y, używana do uczenia i oceny modeli; kolumny kart i inne statystyki z gier nie są cechami modelu.
2. Podział jest po dodatkach: wszystkie pary dodatku testowego są w zbiorze testowym, bo pary jednego dodatku dzielą karty bezbarwne i część kart kolorowych.
3. Wszystko, co się dopasowuje (standaryzacja, średnia w B0, regresja w B1, ewentualna selekcja cech), jest dopasowywane tylko na dodatkach treningowych danej iteracji, jako jeden obiekt `Pipeline` ze scikit-learn.
4. Strojenie hiperparametrów odbywa się w zagnieżdżonej walidacji z podziałem po dodatkach, wewnątrz zbioru treningowego.
5. Reguły regex, podział cech na grupy i progi hipotez zostaną zapisane w repozytorium przed treningiem pierwszego modelu na cechach kart.
6. W teście czasowym model uczy się tylko na dodatkach wydanych przed dodatkiem testowym.

**Odtwarzalność**

- Każdy eksperyment jest opisany plikiem konfiguracyjnym (model, zestaw cech, podzbiór dodatków, seed) i uruchamiany jednym poleceniem.
- Wyniki są zapisywane razem z konfiguracją i identyfikatorem commita, z którego powstały.
- Wersje bibliotek są zapisane w pliku `requirements.txt`.

## D. Modele bazowe i porównawcze

Porównywane są cztery modele o rosnącej złożoności: dwa modele bazowe bez uczenia na cechach kart, model klasyczny i model docelowy. Wszystkie korzystają z tych samych podziałów leave-one-set-out, tych samych cech i tej samej procedury strojenia (sekcja C).

**Wybór i uzasadnienie**

| Model | Rola | Uzasadnienie |
| --- | --- | --- |
| B0: średnia historyczna | model bazowy | Najprostsza prognoza bez informacji o dodatku. Każdy model, który jej nie pobije, nie wnosi nic z zawartości dodatku. |
| B1: regresja liniowa na udziale commonowych stworzeń o koszcie 1–2 | model bazowy | Heurystyka jednej cechy wybranej z góry. W literaturze proste heurystyki bywają prawie tak dobre jak złożone modele \[1\], \[2\], więc pełny model musi pokazać przewagę nad taką regułą. |
| Elastic net | model klasyczny | Regularyzowana regresja liniowa, odpowiednia przy kilkuset obserwacjach i skorelowanych cechach. W \[2\] zwycięskie rozwiązanie opierało się głównie na prostych regresjach. |
| LightGBM (gradient boosting) | model docelowy | Uwzględnia nieliniowości i interakcje cech. Na danych tabelarycznych modele drzewiaste z boostingiem należą do najlepszych \[3\], \[4\]. |

B0 i B1 prognozują od razu tempo formatu. Elastic net i LightGBM prognozują tempo każdej pary, a tempo formatu powstaje jako nieważona średnia tych prognoz.

**Mocne i słabe strony, hiperparametry**

| Model | Mocne strony | Słabe strony | Kluczowe hiperparametry |
| --- | --- | --- | --- |
| B0 | stabilny, bez ryzyka przeuczenia | ignoruje zawartość dodatku | brak |
| B1 | interpretowalny, oparty na wiedzy domenowej | jedna cecha, zależność tylko liniowa | brak |
| Elastic net | stabilny przy małej próbie; współczynniki wprost pokazują wpływ cech | brak interakcji i nieliniowości; wymaga standaryzacji | siła regularyzacji (`alpha`), proporcja L1/L2 (`l1_ratio`) |
| LightGBM | interakcje cech (np. lifegain z bonusami do walki), nieliniowości | ryzyko przeuczenia przy kilkuset obserwacjach; interpretacja tylko przez SHAP | liczba drzew, tempo uczenia, liczba liści, minimalna liczba obserwacji w liściu, regularyzacja L2 |

Przy małej próbie siatka hiperparametrów LightGBM jest celowo wąska i przesunięta w stronę silnej regularyzacji: płytkie drzewa i duża minimalna liczba obserwacji w liściu.

## E. Protokół ewaluacji

Podziały, metryki, testy, progi i model testujący hipotezy zostaną zapisane w repozytorium przed treningiem pierwszego modelu na cechach kart. Zasady przeciwdziałania przeciekowi danych opisuje sekcja C, a ta sekcja opisuje, jak wynik jest liczony i raportowany.

**Podział danych**

| Poziom | Podział | Zastosowanie |
| --- | --- | --- |
| Test (pętla zewnętrzna) | leave-one-set-out: w każdej iteracji jeden dodatek jest testowy, a pozostałe treningowe; iteracja po każdym dodatku | ocena wszystkich modeli, testy H1 i H2 |
| Walidacja (pętla wewnętrzna) | 5-krotna walidacja krzyżowa z podziałem po dodatkach (`GroupKFold`), tylko wewnątrz zbioru treningowego danej iteracji | wybór hiperparametrów elastic net i LightGBM |
| Test czasowy (rolling origin) | dodatki uporządkowane według daty premiery; każdy dodatek, przed którym wyszło co najmniej 10 dodatków z analizy (obecnie od 2023 r.), jest prognozowany przez model uczony tylko na wcześniejszych | porównanie w parach z błędem leave-one-set-out na tych samych dodatkach, czyli ile model zyskuje na tym, że w leave-one-set-out zna też dodatki późniejsze |
| Prognoza prospektywna | prognoza dla nowego dodatku zapisana w repozytorium przed jego premierą i porównana z Y po pojawieniu się danych 17Lands | ocena w warunkach rzeczywistego użycia |

Nie ma jednego stałego zbioru testowego, bo przy około 30 dodatkach pojedynczy podział zostawiłby kilka dodatków testowych, a wynik mocno zależałby od tego, które z nich trafiły do testu. Leave-one-set-out daje błąd dla każdego dodatku, a każdy dodatek jest w chwili testu nowy dla modelu.

**Po co test czasowy.** W leave-one-set-out w treningu są też dodatki wydane po dodatku testowym, a przy prawdziwej prognozie model zna tylko dodatki wcześniejsze. Jeśli zależność między cechami kart a tempem jest stała w czasie, późniejsze dodatki dają tylko więcej danych i oba warianty dadzą podobny błąd. Jeśli ta zależność się zmienia, późniejsze dodatki dają modelowi przewagę, której w prawdziwym użyciu nie ma, bo dodatki z jednego okresu są do siebie najbardziej podobne (struktura boosterów, poziom mocy kart, gracze 17Lands). Dwa przykłady:

- **Ewolucja projektowania kart.** Cechy modelu to głównie udziały, np. udział removalu czy tanich stworzeń. Nawet jeśli same udziały okażą się stabilne w czasie, projektanci mogą zmieniać proporcje siły między kategoriami kart. Gdyby np. stworzenia stawały się silniejsze szybciej niż removal, ten sam udział tanich stworzeń dawałby w nowszym dodatku szybszy format. Testując dodatek w leave-one-set-out, model zna dodatki z obu stron osi czasu, więc taką zmianę widziałby już w danych treningowych. Przy docelowym zastosowaniu, czyli prognozie dla nowego dodatku, ma dane tylko z dodatków wcześniejszych, więc wynik leave-one-set-out mógłby być zawyżony. Test czasowy pozwoli sprawdzić, czy tak jest.
- **Zmiana skokowa.** MKM był pierwszym dodatkiem z Play Boosterami. W leave-one-set-out model zna kilkanaście późniejszych dodatków z Play Boosterami, a przy premierze MKM nie znałby żadnego.

Wykres średniego tempa w czasie tego nie pokaże, bo średnie Y może być stałe, choć zmienia się zależność między cechami a Y. Test czasowy sprawdza więc, czy błąd z leave-one-set-out jest osiągalny w scenariuszu, który praca deklaruje, czyli przy prognozie do przodu.

Część różnicy między testem czasowym a leave-one-set-out może jednak wynikać z mniejszego zbioru treningowego dla wcześniejszych dodatków. Dlatego dla każdego dodatku z testu czasowego zostanie też policzony wariant kontrolny: leave-one-set-out z losowo wybranymi dodatkami treningowymi w tej samej liczbie co w teście czasowym, uśredniony z 10 losowań. Różnica między pełnym leave-one-set-out a wariantem kontrolnym pokaże wpływ liczby dodatków treningowych, a różnica między wariantem kontrolnym a testem czasowym sam wpływ kolejności w czasie.

**Strojenie hiperparametrów**

- B0 i B1 nie mają hiperparametrów. Ich parametry (średnia, współczynniki regresji) są dopasowywane na dodatkach treningowych danej iteracji.
- Elastic net i LightGBM są strojone tą samą procedurą: przeszukanie siatki zapisanej w konfiguracji przed eksperymentem, te same foldy wewnętrzne, porównywalna liczba konfiguracji i to samo kryterium wyboru, czyli MAE tempa formatu na foldach walidacyjnych. Żaden model nie zyskuje więc przewagi z dokładniejszego strojenia.
- Po wyborze hiperparametrów model jest uczony na całym zbiorze treningowym iteracji i dopiero wtedy prognozuje dodatek testowy.
- Pętla wewnętrzna (zaznaczona na diagramie w sekcji C) służy tylko do wyboru hiperparametrów: wewnątrz zbioru treningowego danej iteracji każda konfiguracja jest oceniana na foldach walidacyjnych i wybierana jest ta z najmniejszym błędem. Ten błąd nie jest raportowany jako wynik modelu, bo jest zaniżony: spośród wielu konfiguracji wybierana jest ta, która wypadła najlepiej, częściowo przez przypadek \[5\]. Do wyników trafia tylko błąd na dodatku testowym z pętli zewnętrznej, który w wyborze nie brał udziału.
- Seed jest stały i zapisany w konfiguracji, więc ponowne uruchomienie daje ten sam wynik.

**Metryki**

| Metryka | Definicja | Rola |
| --- | --- | --- |
| MAE tempa formatu \[tury\] | średnia po dodatkach z \|Ŷ(s) − Y(s)\| | główna, rozstrzyga H1 i H2 |
| MAE par \[tury\] | średnia po parach z \|Ŷ(s,p) − Y(s,p)\| | pomocnicza, tylko dla elastic net i LightGBM, bo B0 i B1 nie prognozują par |
| RMSE tempa formatu \[tury\] | pierwiastek ze średniej po dodatkach z (Ŷ(s) − Y(s))² | pomocnicza, mocniej karze pojedyncze duże pomyłki |
| Korelacja Spearmana w obrębie dodatku | korelacja rang Ŷ(s,p) i Y(s,p) w dodatku, uśredniona po dodatkach | pomocnicza, czy model dobrze porządkuje archetypy od najszybszego do najwolniejszego |
| Średnia ze wszystkich gier (sanity check) | Y_all(s): średnia `num_turns` ze wszystkich gier Premier Draft dodatku, bez podziału na pary kolorów; raportowana obok Y(s) razem z różnicą Y_all(s) − Y(s) | pomocnicza, nie rozstrzyga hipotez; pokazuje, jak daleko cel prognozy leży od rzeczywistego tempa rozegranych partii |

MAE jest metryką główną, bo jest wyrażona w turach i da się ją wprost zinterpretować, a przy około 30 dodatkach jest mniej wrażliwa niż RMSE na jeden nietypowy dodatek. Oprócz średnich raportowany jest błąd każdego modelu na każdym dodatku. Średnia ze wszystkich gier odpowiada na inne pytanie („jakie było rzeczywiste tempo rozegranych partii”), więc nie jest punktem odniesienia dla hipotez: wszystkie modele, w tym B0 i B1, są uczone i oceniane na Y(s), czyli średniej po parach.

**Porównania statystyczne**

| Porównanie | Metoda | Charakter |
| --- | --- | --- |
| H1: LightGBM vs lepszy z B0/B1 | jednostronny test Wilcoxona dla par błędów bezwzględnych na dodatkach oraz próg z sekcji A | potwierdzające |
| H2: LightGBM z ocenami ekspertów vs LightGBM | ten sam test na podzbiorze dodatków z ocenami Draftsim | potwierdzające |
| Elastic net vs modele bazowe i vs LightGBM | dwustronny test Wilcoxona | eksploracyjne |
| Ablacja grup cech | różnica MAE względem pełnego LightGBM | eksploracyjne |
| Bez HBG, SIR, PIO, MH3 | powtórzenie porównania z H1 | kontrola odporności wniosku |
| Test czasowy | powtórzenie porównania z H1 oraz dwustronny test Wilcoxona dla błędów LightGBM w teście czasowym i w leave-one-set-out na tych samych dodatkach | kontrola odporności wniosku |
| Ocena względem średniej ze wszystkich gier | MAE prognoz Ŷ(s) LightGBM i lepszego z B0/B1 względem Y_all(s) | analiza wrażliwości: czy przewaga modelu utrzymuje się wobec rzeczywistego tempa rozegranych partii |

Test Wilcoxona jest zalecany do porównywania dwóch modeli na wielu zbiorach danych, bo nie zakłada normalnego rozkładu różnic \[6\]. Tutaj zbiorem jest dodatek, a błędy dwóch modeli na tym samym dodatku tworzą parę. Obie hipotezy są testowane wyłącznie na LightGBM, wskazanym z góry jako model docelowy, a nie na „LightGBM lub elastic net”. Gdyby wystarczyło, że którykolwiek z dwóch modeli pokona modele bazowe, byłyby dwie szanse na przypadkowo istotny wynik i potrzebna byłaby poprawka na wielokrotne testowanie (np. Holma). Przy jednym teście na hipotezę taka poprawka nie jest potrzebna. Pozostałe porównania są eksploracyjne: dla każdego podawana jest różnica MAE, liczba dodatków, na których model był lepszy, oraz wykres różnic błędów na poszczególnych dodatkach. Nie służą one do potwierdzania hipotez.

H1 jest potwierdzona, jeśli w analizie głównej spełnione są oba warunki z sekcji A. Wyniki analizy wrażliwości i testu czasowego są podawane obok, a jeśli wniosek jest w nich inny (np. przewaga LightGBM nad modelami bazowymi znika w teście czasowym), zostanie to opisane jako ograniczenie pracy.

**Ustalenie progów**

Wstępne progi 15% i 5% z sekcji A zostaną ostatecznie ustalone po policzeniu modeli bazowych, ale przed treningiem elastic net i LightGBM. Znane będą wtedy MAE B0 i B1 w turach oraz rozrzut tempa między dodatkami, ale jeszcze nie wynik żadnego modelu na cechach kart. Na tej podstawie zostanie wybrany lepszy z B0/B1 jako punkt odniesienia dla H1, a każdy próg zostanie przeliczony na tury i porównany z szumem pomiaru Y(s), czyli błędem standardowym średniej `num_turns`. Jeśli próg okaże się mniejszy niż ten szum, zostanie podniesiony, bo tak małej poprawy nie dałoby się odróżnić od szumu. Ostateczne progi, wybrany model bazowy i model testujący hipotezy zostaną zapisane w repozytorium z tagiem.

**Ochrona przed zawyżeniem wyników**

1. Dodatek testowy danej iteracji nie jest używany do żadnej decyzji: strojenia, wyboru cech, wyboru modelu ani progów.
2. Raportowane są wszystkie zaplanowane porównania, także niekorzystne dla modelu docelowego, razem z błędami na każdy dodatek.
3. Zmiana po zobaczeniu wyników, np. poprawka reguły regex, jest dozwolona tylko wtedy, gdy wynika ze znaczenia kart, a nie z wyniku. Obejmuje wtedy wszystkie dodatki, wymaga ponownego uruchomienia całego eksperymentu i jest opisana w pracy jako odstępstwo od planu.
4. Każde uruchomienie jest zapisane z konfiguracją i identyfikatorem commita (sekcja C), więc widać, ile wariantów sprawdzono przed podaniem wyniku.

## F. Ocena ryzyka i plan wykonalności

Wąskim gardłem projektu nie są obliczenia, tylko praca nad danymi: tabela kart z wagami częstości i reguły regex. Modele uczą się na około 300 obserwacjach, więc cały projekt da się wykonać na zwykłym laptopie bez GPU, a Google Colab jest środowiskiem zapasowym.

**Wymagania obliczeniowe i czas**

| Etap | Skala | Szacowany czas |
| --- | --- | --- |
| Pobranie i agregacja danych 17Lands | około 30 plików; setki tysięcy gier i około 1500 kolumn na dodatek (np. LCI: ok. 824 tys. gier) | jednorazowo, zależnie głównie od pobierania; czytane są tylko potrzebne kolumny, dodatek po dodatku |
| Scryfall i Draftsim | jeden plik bulk Scryfall i kilkanaście snapshotów Draftsim | minuty |
| Pojedyncze dopasowanie modelu | około 300 obserwacji, kilkadziesiąt cech | ułamek sekundy |
| Wszystkie eksperymenty | szacunkowo ok. 150 tys. dopasowań LightGBM (analiza główna, wariant bez nietypowych dodatków, ablacja, RQ2, test czasowy z wariantem kontrolnym) | ok. 1–2 godzin na jednym rdzeniu, mniej przy obliczeniach równoległych; elastic net i modele bazowe są pomijalne |

Czasy obliczeń są szacunkiem i zostaną sprawdzone przy pierwszym pełnym uruchomieniu.

**Ryzyka techniczne i plan awaryjny**

| Ryzyko | Skutek | Plan awaryjny |
| --- | --- | --- |
| Zmiana adresów lub formatu plików 17Lands (kiedyś już się zdarzyło) | brak danych dla części dodatków | adresy brane z katalogu API; po pobraniu zapisywana jest zagregowana tabela Y z datą pobrania, więc dalsza praca nie zależy od dostępności plików |
| Inny typ wydarzenia w danych TRK (PremierDraftCombined) | Y dla TRK może nie być porównywalne z innymi dodatkami | sprawdzenie zawartości pliku; jeśli to nie zwykły Premier Draft, TRK zostanie wykluczony, a powód opisany w dokumencie „Dodatki w analizie” |
| Niejasna definicja `num_turns` | błędna interpretacja jednostki (tury gry czy tury gracza) | weryfikacja w zadaniu 5 na kolumnach `drawn_`; dla porównania modeli wystarcza, że definicja jest taka sama dla wszystkich dodatków |
| Niepełne dane o składzie boosterów (dodatkowe arkusze, Play Boostery) | błędne wagi kart w puli | uproszczone wagi według rzadkości i typu boostera, opisane jako założenie |
| Reguły regex pomijają część kart (np. removal) | zaszumione cechy | walidacja na tagach Scryfall Tagger dla starszych dodatków przed zamrożeniem reguł |
| Mało dodatków ze snapshotami Draftsim albo zmiany struktury strony | za mały podzbiór do testu H2 | jeśli podzbiór okaże się zbyt mały, RQ2 zostanie przedstawione jako analiza eksploracyjna zamiast testu hipotezy |
| LightGBM przeucza się przy około 300 obserwacjach | model docelowy nie pokonuje elastic net ani modeli bazowych | węższa siatka i mniej cech (agregaty grup); wynik negatywny zostanie zaraportowany jako odpowiedź na RQ1 |
| Opóźnienie przy inżynierii cech | brak czasu na pełny zestaw cech | najpierw podstawowe grupy (krzywa many, stworzenia, słowa kluczowe, removal), a synergie i signpost jako rozszerzenie |

**Harmonogram**

Harmonogram jest powiązany z kolejnymi zadaniami seminarium.

| Etap | Zadania | Zakres | Punkt kontrolny |
| --- | --- | --- | --- |
| Przygotowanie danych | 4–6 | repozytorium i skrypty pobierania (4); Y z 17Lands, weryfikacja `num_turns` i EDA (5); tabela kart, wagi, cechy i walidacja reguł regex (6) | zamrożenie reguł regex i grup cech (tag w repozytorium) |
| Modele bazowe | 7 | B0 i B1 w leave-one-set-out; ustalenie progów; elastic net z walidacją zagnieżdżoną | progi H1 i H2 zapisane przed treningiem elastic net |
| Optymalizacja modelu | 8 | LightGBM, strojenie, analiza przeuczenia, wariant z ocenami Draftsim | komplet prognoz z leave-one-set-out |
| Ewaluacja i analiza | 9 | testy H1 i H2, test czasowy z wariantem kontrolnym, wariant bez nietypowych dodatków, ablacja, SHAP | odpowiedzi na RQ1 i RQ2 |
| Opis i domknięcie | 10–12 | rozdziały metodyczne, przegląd całości, wnioski i ograniczenia; prognoza prospektywna, jeśli w tym czasie wyjdzie nowy dodatek | wersja robocza rozdziałów technicznych |

Do odpowiedzi na RQ1 wystarcza zakres minimalny: Y z 17Lands, podstawowe grupy cech oraz B0, B1, elastic net i LightGBM w leave-one-set-out z testem czasowym. RQ2, cechy synergii i signpost oraz prognoza prospektywna są rozszerzeniami, które w razie opóźnień można ograniczyć bez utraty głównego wyniku.

## Bibliografia

\[1\] T. Rigaux, H. Kashima, „Predicting drafted deck strength for »Magic: the Gathering«”, *Proc. 2026 IEEE Conference on Games (CoG)*, 2026. DOI: 10.1109/CoG67430.2026.11778840. arXiv:2607.04782.

\[2\] Q. H. Vu, D. Ruta, A. Ruta, L. Cen, „Predicting win-rates of Hearthstone decks: Models and features that won AAIA'2018 data mining challenge”, *Proc. FedCSIS 2018*, ACSIS vol. 15, s. 197–200. DOI: 10.15439/2018F363.

\[3\] M. Fernández-Delgado *et al.*, „An extensive experimental survey of regression methods”, *Neural Networks*, vol. 111, s. 11–34, 2019. DOI: 10.1016/j.neunet.2018.12.010.

\[4\] D. McElfresh *et al.*, „When do neural nets outperform boosted trees on tabular data?”, *NeurIPS 2023, Datasets and Benchmarks Track*, 2023. arXiv:2305.02997.

\[5\] G. C. Cawley, N. L. C. Talbot, „On over-fitting in model selection and subsequent selection bias in performance evaluation”, *Journal of Machine Learning Research*, vol. 11, s. 2079–2107, 2010.

\[6\] J. Demšar, „Statistical comparisons of classifiers over multiple data sets”, *Journal of Machine Learning Research*, vol. 7, s. 1–30, 2006.
