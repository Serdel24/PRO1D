# Zadanie 2: Systematyczny przegląd literatury

**Temat pracy:** Wykorzystanie metod uczenia maszynowego do przewidywania tempa rozgrywki w formatach limited w grze Magic: The Gathering.

## A. Strategia wyszukiwania i dobór źródeł

**Bazy:** IEEE Xplore, arXiv, Google Scholar. Artykuł o zmianie struktury boosterów pochodzi od wydawcy gry (Wizards of the Coast).

| Nr  | Zapytanie                                                                                                            | Cel                                                |
|-----|----------------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| Q1  | "Magic The Gathering" AND (draft OR drafting OR limited)                                                             | prace o MTG                                        |
| Q2  | ("collectible card game" OR Hearthstone) AND (deck OR card) AND (predict\* OR "win rate")                            | analogiczne problemy w innych grach karcianych     |
| Q3  | ("game length" OR "game duration" OR "match length") AND ("game design" OR "game balance")                           | długość gry jako miara projektowa                  |
| Q4  | ("unseen cards" OR "new set" OR "day-zero" OR "zero-shot") AND ("card game" OR "Magic The Gathering" OR Hearthstone) | uogólnianie na nowe dodatki                        |
| Q5  | "cross-validation strategies"                                                                                        | walidacja przy danych grupowanych                  |
| Q6  | "model selection" AND "selection bias" AND "performance evaluation"                                                  | strojenie modelu a zawyżona ocena                  |
| Q7  | "statistical comparisons" AND "multiple data sets"                                                                   | porównanie modeli na wielu zbiorach danych         |
| Q8  | "leakage" AND "machine learning"                                                                                     | przeciek danych                                    |
| Q9  | "regression methods"                                                                                                 | porównanie metod regresji                          |
| Q10 | "tabular data" AND "gradient boosting"                                                                               | sieci a gradient boosting na danych tabelarycznych |

**Włączane:** prace, w których wejściem jest zestaw kart lub talia, a wyjściem wielkość opisująca rozgrywkę; prace metodologiczne o walidacji i porównywaniu modeli i recenzowane benchmarki. **Wykluczane:** gry niekarciane, artykuły związane ze sportem, sterowanie agentem bez analizy kart. **Zakres czasowy:** bez ograniczenia; prace o MTG pochodzą z lat 2021–2026, bo publiczne dane 17Lands istnieją od ok. 2020 r.

**Wynik:** 4 recenzowane prace dziedzinowe [\[1\]](#bib1)–[\[3\]](#bib3), [\[8\]](#bib8), 4 metodologiczne [\[4\]](#bib4)–[\[7\]](#bib7), 1 preprint [\[9\]](#bib9), 1 artykuł od wydawcy [\[10\]](#bib10) i 2 artykuły benchmarkowe [\[11\]](#bib11)–[\[12\]](#bib12).

## B. Tematyczna organizacja literatury

### B.1. Uczenie z danych o kartach MTG

Prace o MTG modelują **pojedynczą decyzję lub talię w obrębie dodatku**. Ward *et al.* [\[1\]](#bib1) porównali heurystyki, naiwny klasyfikator Bayesa i sieć głęboką w odtwarzaniu wyborów graczy w drafcie (dane Draftsim); najlepsza była sieć. Bertram *et al.* [\[2\]](#bib2) zastąpili kodowanie kart one-hot cechami kart, osadzeniem tekstu i obrazem karty, by przewidywać wybory także dla kart niewidzianych w treningu. Celowo nie używają statystyk 17Lands, więc test na nowym dodatku opiera się tylko na informacjach sprzed premiery. Pozostałe prace z 2026 r. rozwijają ten kierunek na dwa sposoby. DraftFM [\[9\]](#bib9) (preprint) nadal przewiduje wybory w drafcie, ale na zupełnie nowym dodatku („dzień zero”), opisując kartę 391 cechami i osadzeniem tekstu zasad. Rigaux i Kashima [\[8\]](#bib8) zmieniają zmienną celu: zamiast pojedynczego wyboru przewidują siłę całej wydraftowanej talii, co jest bliskie mojej pracy - predykcja metryki na podstawie zbioru kart.

**Wyniki zależą przede wszystkim od podziału** **danych.** Przy podziale wewnątrz dodatku drafty z tego samego dodatku trafiają losowo do treningu i do testu, więc model zna już karty z testu i sprawdza się głównie, czy zapamiętał, jak gracze je oceniają. Przy teście na nowym dodatku cały dodatek jest odłożony, karty są dla modelu w większości nowe i musi je ocenić wyłącznie na podstawie ich cech. Tylko ten drugi wariant odpowiada prognozie przed premierą, czyli sytuacji z tej pracy. Widać to przy porównaniu w obrębie jednej pracy. W [\[2\]](#bib2) ten sam model przewiduje wybory graczy na znanym dodatku z trafnością ok. 66–67%, a na nowym 37–46% (zależnie od liczby dodatków w treningu). W [\[9\]](#bib9) trafność na odłożonych draftach ze znanych dodatków wynosi ok. 69%, a na trzech nowych dodatkach 51–60%. W [\[8\]](#bib8) na nowym dodatku model bez statystyk 17Lands nie jest lepszy od regresji liniowej i przegrywa z prostą heurystyką.

**Metryki:** [\[1\]](#bib1), [\[2\]](#bib2) i [\[9\]](#bib9) mierzą trafność przewidywania pojedynczego wyboru (top-1, log-loss), a [\[8\]](#bib8) korelację Spearmana między przewidzianym a zaobserwowanym win rate talii.

**Wniosek:** reprezentacja kart przez cechy, tekst i obraz działa na kartach niewidzianych [\[2\]](#bib2), [\[9\]](#bib9), ale sam tekst karty przetworzony gotowym modelem językowym wypada z tych reprezentacji najsłabiej [\[2\]](#bib2). Najsilniejsze cechy (statystyki 17Lands) **nie istnieją przed premierą** [\[8\]](#bib8). Żadna praca nie modeluje długości gry.

### B.2. Predykcja z kompozycji talii w innych grach karcianych

Konkurs AAIA'18 dotyczył przewidywania odsetka zwycięstw talii w Hearthstone z samego składu talii, bez rozegranych nią gier [\[3\]](#bib3). Gra, zmienna celu i dane (gry botów) różnią się od tej pracy; jest to analogia w sposobie reprezentacji talii i w sytuacji „przed premierą”, a nie w celu predykcji. Zwycięskie rozwiązanie łączyło dwie regresje logistyczne i jedną sieć neuronową na cechach z atrybutów kart (koszt, atak, wytrzymałość) [\[3\]](#bib3). **Metryka:** RMSE.

**Wniosek:** proste, regularyzowane modele na zagregowanych cechach kart są konkurencyjne wobec sieci neuronowych.

### B.3. Metodologia dla małych, grupowanych danych

- **Walidacja grupowana** [\[4\]](#bib4): przy danych hierarchicznych cała grupa (tu: dodatek) musi trafić do zbioru testowego, inaczej wyniki są zawyżone.

- **Walidacja zagnieżdżona** [\[5\]](#bib5): strojenie na tym samym podziale, na którym mierzy się błąd, daje optymistyczne wyniki, szczególnie przy małych zbiorach.

- **Porównanie modeli** [\[6\]](#bib6): test Wilcoxona dla par na wielu zbiorach (tu: dodatkach) uzasadnia test z H1 (H1: model obniża MAE o ≥ 15% względem najlepszego modelu bazowego).

- **Przeciek danych** [\[7\]](#bib7): główna przyczyna nieodtwarzalnych wyników ML; tu dotyczy ocen ekspertów poprawianych po premierze.

### B.4. Raporty branżowe i benchmarkowe

- **Zmiana składu boosterów** [\[10\]](#bib10). Od dodatku *Murders at Karlov Manor* (2024) Play Boostery zastąpiły Draft Boostery: 14 kart do gry zamiast 15, ok. 3 karty common mniej i do 4 kart rare lub mythic. Dla pracy oznacza to **zmianę rozkładu danych** w trakcie okresu objętego zbiorem: częstość kart w boosterze trzeba liczyć według typu boostera, a test czasowy na najnowszych dodatkach sprawdzi, czy model przenosi się na nowe warunki.

- **Benchmark metod regresji** [\[11\]](#bib11). Porównanie 77 modeli regresji z 19 rodzin (m.in. regresja liniowa, ridge, lasso, las losowy, boosting, SVR, sieci neuronowe) na 83 zbiorach z repozytorium UCI. Najlepiej wypadły modele drzewiaste (m.in. Cubist, gradient boosting, extraTrees), a zwykła regresja liniowa traciła do najlepszego modelu w medianie 0,15 R². To jedyne źródło w przeglądzie dotyczące wyłącznie regresji. Wspiera wybór lasu losowego i gradient boostingu, a regularyzowana regresja liniowa pozostaje prostym punktem odniesienia.

- **Benchmark modeli tabelarycznych** [\[12\]](#bib12). Porównanie 19 algorytmów na 176 zbiorach pokazuje, że różnica między sieciami a gradient boostingiem jest często pomijalna, a lekkie strojenie boostingu daje więcej niż wybór rodziny modeli. Dla bardzo małych zbiorów najlepiej wypadł TabPFN. Wspiera to wybór modeli drzewiastych i regularyzowanych zamiast sieci, a TabPFN jest możliwym rozszerzeniem.

## C. Tabela porównawcza

| Autorzy, rok                          | Sformułowanie problemu                                                                                                                                                                                | Dane                                                                                              | Metody                                                                                                                                                 | Metryki                                                                  | Kluczowe wyniki                                                                                                                                                                                                                                                 | Ograniczenia                                                                                                                                                                                                                     |
|---------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Ward *et al.*, 2021 [\[1\]](#bib1)    | Klasyfikacja: którą kartę z paczki wybierze człowiek w drafcie. Wejście: zawartość paczki i dotychczasowe picki; wyjście: wybrana karta.                                                              | Draftsim: 107 949 draftów z jednego dodatku (M19); ludzie draftujący przeciw botom                | heurystyki (losowa, według rzadkości, heurystyka Draftsim), naiwny Bayes, sieć głęboka                                                                 | trafność top-1                                                           | sieć 48,7%, heurystyka Draftsim 44,5%, Bayes 43,4%, wybór losowy 22%; test wewnątrz dodatku                                                                                                                                                                     | jeden dodatek, brak testu na nowych danych; drafty symulowane, część graczy mogła wybierać losowo                                                                                                                                |
| Bertram *et al.*, 2026 [\[2\]](#bib2) | Klasyfikacja jak w [\[1\]](#bib1) - predykcja ludzkiego wyboru podczas draftu, ale także dla kart nieobecnych w treningu. Pytanie badawcze: jaka reprezentacja karty pozwala uogólniać na nowe karty. | 17Lands: 19 dodatków (od KTK do MH3), ok. 95 mln picków w treningu; test na 1 nowym dodatku (BRO) | sieć syjamska; reprezentacje karty: losowy wektor, sam tekst (gotowy model językowy SBERT), cechy + tekst, obraz, cechy + obraz; bez statystyk 17Lands | trafność top-1                                                           | znany dodatek (NEO): ok. 66% przy każdej reprezentacji; nowy dodatek (BRO) przy treningu na 1 dodatku: losowy wektor 23% (poziom zgadywania), sam tekst 29%, cechy + tekst 33%, obraz 36%, cechy + obraz 37%; przy treningu na 18 dodatkach (cechy + obraz) 46% | każdy wybór traktowany niezależnie; reprezentacje porównane przy treningu na 1 dodatku; uogólnienie sprawdzone tylko na 1 dodatku (BRO), wyników dla innych autorzy nie pokazują; jedynym punktem odniesienia jest losowy wektor |
| Vu *et al.*, 2018 [\[3\]](#bib3)      | Regresja: odsetek zwycięstw talii Hearthstone (30 kart) prowadzonej przez każdego z 4 botów. Wejście: sam skład talii; wyjście: win rate pary talia × bot                                             | AAIA'18: 400 talii treningowych, ok. 300 tys. gier botów; atrybuty kart z zewnętrznego API        | 2 regresje logistyczne (osobno dla botów i dla klas bohatera) i sieć gęsta, uśrednione; cechy: liczba kopii kart + 17 statystyk talii                  | RMSE                                                                     | uśrednienie lepsze od pojedynczych modeli (5,40 vs 5,89–6,00 na publicznej tablicy wyników); 1. miejsce w rankingu końcowym                                                                                                                                     | gry botów, nie ludzi; wagi uśredniania dobrane na publicznej tablicy wyników                                                                                                                                                     |
| Rigaux, Kashima, 2026 [\[8\]](#bib8)  | Regresja: win rate wydraftowanej talii w kolejnych grach, przewidywany po każdym picku. Wejście: sekwencja draftu (paczki i wybrane karty); wyjście: win rate talii.                                  | 17Lands: 12 dodatków z lat 2023–2025, ok. 1,36 mln draftów; test na 1 nowym dodatku               | enkoder na osadzeniach tekstu kart, opcjonalnie ze statystykami 17Lands; regresja liniowa; heurystyka: średni win rate 17Lands 23 najlepszych kart     | korelacja Spearmana między przewidzianym a zaobserwowanym win rate talii | nowy dodatek: enkoder bez statystyk 17Lands 0,09, regresja liniowa 0,07, heurystyka 0,14, enkoder ze statystykami 0,15; górny limit ok. 0,23 przez szum celu                                                                                                    | zaszumiony cel: talia rozgrywa tylko 3–9 gier, bo event kończy się po 7 zwycięstwach lub 3 porażkach; gracze 17Lands nie są reprezentatywni (średni win rate ok. 55%); uogólnienie sprawdzone tylko na 1 dodatku                 |
| Ward, 2026 [\[9\]](#bib9)\*           | Klasyfikacja: wybór karty w drafcie na dodatku, z którego nie ma jeszcze żadnych danych z gier („dzień zero”). Wejście: paczka i dotychczasowe picki; wyjście: wybrana karta.                         | 17Lands: 149 mln picków z 29 dodatków; test na 3 nowych dodatkach                                 | model wyboru dyskretnego (1,6 mln parametrów); karta opisana 391 cechami i stałym osadzeniem tekstu                                                    | trafność top-1, log-loss                                                 | znane dodatki: 68,6%; nowe dodatki: 51–60%                                                                                                                                                                                                                      | rozmiar wektora karty (128, 256 lub 512) wybrany na tych samych 3 dodatkach testowych; brak modeli bazowych uruchomionych na tych samych danych                                                                                  |

\* preprint bez recenzji

## D. Analiza krytyczna i luka badawcza

**Powtarzające się ograniczenia:**

1.  **Ocena wewnątrz dodatku.** Ward *et al.* [\[1\]](#bib1) przewidują wybory graczy w drafcie, ale testują model tylko na draftach z tego samego dodatku, na którym go trenowali. Taki wynik nie mówi, jak model poradzi sobie z dodatkiem przed premierą. W pracach, które raportują oba warianty, trafność przewidywania wyboru karty na nowym dodatku wyraźnie spada: z ok. 66–67% do 37–46% w [\[2\]](#bib2) i z ok. 69% do 51–60% w [\[9\]](#bib9).

2.  **Cechy dostępne dopiero po premierze.** W [\[8\]](#bib8) najwięcej daje opis karty statystykami 17Lands, czyli jej średnim win rate w grach, w których była w talii, na ręce startowej lub została dobrana. Te statystyki powstają dopiero z gier rozegranych po premierze. Przy przewidywaniu win rate wydraftowanej talii na nowym dodatku enkoder bez nich (korelacja Spearmana 0,09) wypada porównywalnie z regresją liniową (0,07), a enkoder z nimi osiąga 0,15. Bertram *et al.* [\[2\]](#bib2) celowo ich nie używają, żeby test na nowym dodatku korzystał tylko z informacji sprzed premiery. Przy przewidywaniu wyboru karty osiągają wtedy 46% trafności, wobec ok. 22% przy zgadywaniu.

3.  **Słabe lub brakujące modele bazowe.** DraftFM [\[9\]](#bib9) i [\[2\]](#bib2), przewidujące wybory w drafcie na nowym dodatku, porównują się na tych samych draftach tylko z wyborem losowym; w [\[2\]](#bib2) jest nim losowy wektor karty, który na nowym dodatku daje poziom zgadywania. Tam, gdzie proste modele są raportowane, trudno je wyraźnie pobić. Przy przewidywaniu wyboru karty sieć w [\[1\]](#bib1) wyprzedza heurystykę Draftsim o ok. 4 punkty procentowe (48,7% wobec 44,5%). Przy przewidywaniu win rate talii heurystyka w [\[8\]](#bib8) (średni win rate 17Lands 23 najlepszych kart talii, korelacja 0,14) jest prawie tak dobra jak najlepszy model (0,15), a w konkursie na przewidywanie win rate talii Hearthstone [\[3\]](#bib3) zwycięskie rozwiązanie opierało się głównie na dwóch regresjach logistycznych.

4.  **Strojenie na zbiorze, na którym raportuje się wynik.** W DraftFM [\[9\]](#bib9) rozmiar wektora karty (128, 256 lub 512) wybrano według trafności przewidywania wyboru karty na tych samych 3 dodatkach, na których podano wynik końcowy; autorzy nazywają je dodatkami deweloperskimi, nie testowymi. Różnice między rozmiarami były małe (0,21 punktu procentowego), więc zawyżenie jest tu niewielkie, ale przy większych różnicach i małej liczbie grup taki dobór daje wyraźnie optymistyczny wynik [\[5\]](#bib5). W [\[3\]](#bib3) przewagę uśredniania modeli nad pojedynczymi modelami przy przewidywaniu win rate talii (RMSE 5,40 wobec 5,89–6,00) pokazano na publicznej tablicy wyników, na której dobrano wagi uśredniania.

5.  **Brak interpretacji.** Prace [\[8\]](#bib8) i [\[9\]](#bib9) raportują trafność lub korelację, ale nie wskazują, które własności kart decydują o prognozie. W [\[8\]](#bib8), przewidującym win rate talii, jedyną analizą tego typu jest porównanie wariantów ze statystykami 17Lands i bez nich, a w [\[9\]](#bib9) analizy zachowania modelu przy wyborach w drafcie są opisowe. Bertram *et al.* [\[2\]](#bib2) badają przestrzeń, w której model umieszcza karty i talie: karty grupują się według koloru, a w grupach układają według siły (win rate karty na ręce według 17Lands), choć model uczył się tylko z wyborów graczy. Pokazuje to, co model wie o kartach, ale nie to, które cechy (np. koszt many czy słowa kluczowe) decydują o przewidywanym wyborze.

6.  **Zmiany warunków między dodatkami.** Od 2024 r. Play Boostery zmieniły skład paczek: 14 kart zamiast 15, mniej kart common, więcej rare i mythic [\[10\]](#bib10). Prace [\[2\]](#bib2), [\[8\]](#bib8) i [\[9\]](#bib9) trenują na dodatkach sprzed tej zmiany i po niej. DraftFM [\[9\]](#bib9) uwzględnia tylko rozmiar paczki (13, 14 lub 15 kart) jako cechę wejściową, [\[2\]](#bib2) zakłada paczki 15-kartowe, a [\[8\]](#bib8) nie opisuje, jak traktuje różne rozmiary paczek. Żadna z prac nie sprawdza, czy zmiana składu paczek wpływa na trafność przewidywania wyborów lub win rate talii.

**1. Co pozostaje niedostatecznie zbadane?** Prace skupiają się na symulowaniu ludzkich wyborów podczas draftu oraz na przewidywaniu siły talii. Nie przeprowadzają prognozy własności całego formatu jak np. jego tempo z zawartości dodatku znanej przed premierą.

**2. Gdzie metody zawodzą?** Na nowym dodatku, gdy model nie ma statystyk 17Lands: trafność przewidywania wyboru karty w drafcie wyraźnie spada [\[2\]](#bib2), [\[9\]](#bib9), a przy przewidywaniu win rate talii model nie jest lepszy od regresji liniowej [\[8\]](#bib8).

**3. Jaka słabość uzasadnia podejście?** Ocena wewnątrz dodatku i zależność od cech po premierze. Praca odpowiada na to cechami wyłącznie sprzed premiery z kontrolą przecieku [\[7\]](#bib7), walidacją leave-one-set-out ze strojeniem zagnieżdżonym [\[4\]](#bib4), [\[5\]](#bib5) oraz porównaniem z modelami bazowymi testem Wilcoxona [\[6\]](#bib6). RQ2 sprawdza, czy przedpremierowe oceny ekspertów częściowo zastępują niedostępne statystyki 17Lands.

## E. Pozycjonowanie pracy

**Różnice względem literatury:** inna zmienna celu (średnia liczba tur zamiast wyboru karty lub zwycięstwa), inna jednostka (dodatek × para kolorów, agregowana do formatu), ścisły warunek „przed premierą”, mała próba (≤ 350 obserwacji, 35 grup). Wkładem nie jest nowa metoda uczenia, lecz nowe sformułowanie problemu, zbiór danych na poziomie formatu i ocena, czy problem jest rozwiązywalny.

**Wymiary porównania:** cechy kart vs. średnia historyczna (B0) i heurystyka jednej cechy (B1) (RQ1); cechy kart vs. cechy + oceny ekspertów (RQ2). Zbadanie, jakie cechy mają największy wpływ na tempo formatu.

| Model bazowy                                                                               | Uzasadnienie                                                                |
|--------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------|
| B0: średnia historyczna wszystkich dodatków                                                | najprostszy punkt odniesienia                                               |
| B1: regresja liniowa na jednej cesze: udział stworzeń o koszcie many 1–2 wśród kart common | prosta heurystyka - duża liczba tanich stworzeń powinna dawać szybki format |

**Rozważane modele**:

- **Elastic Net**: regresja liniowa na wszystkich cechach dodatku. Sprawdza, czy wiele cech daje więcej niż jedna cecha w B1, a jej współczynniki pokazują, które cechy wpływają na tempo. Modele liniowe były konkurencyjne przy przewidywaniu win rate talii [\[3\]](#bib3), [\[8\]](#bib8).

- **Las losowy i gradient boosting**: modele drzewiaste, które uwzględniają zależności nieliniowe i interakcje między cechami. Na danych tabelarycznych zwykle wypadają najlepiej [\[11\]](#bib11), [\[12\]](#bib12).

Sieci głębokie nie są uzasadnione przy tej liczbie obserwacji.

**Metryki:** MAE formatu (główna), MAE na parę i RMSE (jak w [\[3\]](#bib3)), korelacja Spearmana w obrębie dodatku (przewidywana vs. rzeczywista hierarchia tempa par kolorów), jak w [\[8\]](#bib8).

## Bibliografia

### Recenzowane prace dziedzinowe

<span id="bib1" class="anchor"></span>\[1\] H. N. Ward, D. J. Brooks, D. Troha, B. Mills, A. S. Khakhalin, „AI solutions for drafting in Magic: the Gathering", *Proc. 2021 IEEE Conference on Games (CoG)*, 2021. DOI: 10.1109/CoG52621.2021.9619100.

<span id="bib2" class="anchor"></span>\[2\] T. Bertram, J. Fürnkranz, M. Müller, „Drafting »Magic: The Gathering« with high-dimensional card embeddings", *IEEE Transactions on Games*, vol. 18, nr 3, s. 483–492, 2026. DOI: 10.1109/TG.2025.3646029. Rozszerzona wersja artykułu z *Proc. 2024 IEEE Conference on Games (CoG)*, DOI: 10.1109/CoG60054.2024.10645602.

<span id="bib3" class="anchor"></span>\[3\] Q. H. Vu, D. Ruta, A. Ruta, L. Cen, „Predicting win-rates of Hearthstone decks: Models and features that won AAIA'2018 data mining challenge", *Proc. FedCSIS 2018*, ACSIS vol. 15, s. 197–200. DOI: 10.15439/2018F363.

<span id="bib8" class="anchor"></span>\[8\] T. Rigaux, H. Kashima, „Predicting drafted deck strength for »Magic: the Gathering«", *Proc. 2026 IEEE Conference on Games (CoG)*, 2026. DOI: 10.1109/CoG67430.2026.11778840. arXiv:2607.04782.

### Recenzowane prace metodologiczne

<span id="bib4" class="anchor"></span>\[4\] D. R. Roberts *et al.*, „Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure", *Ecography*, vol. 40, nr 8, s. 913–929, 2017. DOI: 10.1111/ecog.02881.

<span id="bib5" class="anchor"></span>\[5\] G. C. Cawley, N. L. C. Talbot, „On over-fitting in model selection and subsequent selection bias in performance evaluation", *JMLR*, vol. 11, s. 2079–2107, 2010.

<span id="bib6" class="anchor"></span>\[6\] J. Demšar, „Statistical comparisons of classifiers over multiple data sets", *JMLR*, vol. 7, s. 1–30, 2006.

<span id="bib7" class="anchor"></span>\[7\] S. Kapoor, A. Narayanan, „Leakage and the reproducibility crisis in machine-learning-based science", *Patterns*, vol. 4, nr 9, 100804, 2023. DOI: 10.1016/j.patter.2023.100804.

### Preprinty (bez recenzji)

<span id="bib9" class="anchor"></span>\[9\] B. Ward, „DraftFM: A foundation model for day-zero drafting in Magic: The Gathering", arXiv:2608.19568, 2026.

### Raporty branżowe i benchmarkowe

<span id="bib10" class="anchor"></span>\[10\] M. Rosewater, „What are Play Boosters?", Wizards of the Coast, 16.10.2023, https://magic.wizards.com/en/news/making-magic/what-are-play-boosters (dostęp: 08.12.2026).

<span id="bib11" class="anchor"></span>\[11\] M. Fernández-Delgado *et al.*, „An extensive experimental survey of regression methods", *Neural Networks*, vol. 111, s. 11–34, 2019. DOI: 10.1016/j.neunet.2018.12.010.

<span id="bib12" class="anchor"></span>\[12\] D. McElfresh *et al.*, „When do neural nets outperform boosted trees on tabular data?", *NeurIPS 2023, Datasets and Benchmarks Track*, 2023. arXiv:2305.02997.

### Źródła danych

Dane gier 17Lands, „Public datasets", https://www.17lands.com/public_datasets (kolumny m.in. num_turns, on_play, won, main_colors); Scryfall API, https://scryfall.com/docs/api; oceny kart Draftsim w wersjach archiwalnych Internet Archive, https://web.archive.org/ (dostęp: 08.12.2026).
