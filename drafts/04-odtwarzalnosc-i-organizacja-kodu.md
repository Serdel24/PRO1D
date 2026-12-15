# Zadanie 4: Odtwarzalność i organizacja kodu

**Temat pracy:** Wykorzystanie metod uczenia maszynowego do przewidywania tempa rozgrywki w formatach limited w grze Magic: The Gathering.

## A. Struktura repozytorium i modułowość

Potok z dokumentu 03 (sekcja C): dane → przygotowanie → model → ewaluacja.

| Katalog | Zawartość | W Gicie |
| --- | --- | --- |
| `config/` | `base.yaml` (ścieżki, źródła, definicja Y, seed), `sets.yaml` (dodatki, pary, flagi), `experiments/` (plik na eksperyment) | tak |
| `data/raw/` | surowe pliki 17Lands i Scryfall | nie, pobierane skryptem |
| `data/processed/` | Y(s,p), Y(s), metadane dodatków | nie, odtwarzane skryptem |
| `data/manifest/` | adres, data pobrania i SHA-256 każdego surowego pliku | tak |
| `src/` | moduły: `data`, `modeling`, `evaluation`, `utils` | tak |
| `scripts/` | punkty wejścia, każdy z argumentem `--config` | tak |
| `models/` | lokalne kopie modeli | nie, model odtwarza się z konfiguracji i commita |
| `notebooks/` | tylko eksploracja i wykresy | tak |
| `reports/` | `runs/` (wyniki uruchomień), `figures/` | tylko uruchomienia cytowane w pracy |
| `tests/` | testy jednostkowe (pytest) | tak |
| `drafts/`, `docs/` | odpowiedzi na zadania seminarium (.md robocze, .docx do oddania) | tak |

**Moduły i skrypty.** Logika jest w `src/`, a skrypty w `scripts/` tylko wczytują konfigurację, wywołują funkcje z `src/` i zapisują wynik. Ta sama funkcja liczy więc zmienną celu w skrypcie, w teście i w notatniku.

**Ścieżki i przepływ danych.** Wszystkie ścieżki są w konfiguracji, względne wobec katalogu repozytorium. Każdy etap czyta tylko plik zapisany przez poprzedni, więc nie ma kroków przetwarzania wykonywanych ręcznie albo tylko w notatniku. Zasada dla notatników jest zapisana w `notebooks/README.md`: notatnik czyta gotowe tabele i rysuje wykresy, ale nie tworzy danych, z których korzysta model.

**Stan obecny.** Działa pobieranie danych, przygotowanie zmiennej celu, pętla ewaluacji (leave-one-set-out i test czasowy) oraz B0. Potok sprawdzają test dymny na syntetycznych plikach w formacie 17Lands i testy jednostkowe.

## B. Środowisko i zależności

| Element | Ustalenie |
| --- | --- |
| Python | 3.11 (sprawdzone na 3.11.18), zapisane w `pyproject.toml` |
| Biblioteki | `requirements.txt` z dokładnymi wersjami zależności bezpośrednich (numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, pyyaml 6.0.4, requests 2.34.2, pytest 9.2.0) i pośrednich (m.in. scipy 1.17.1, joblib 1.6.0) |
| Instalacja | środowisko `venv`, `pip install -r requirements.txt`, `pip install -e .` |
| Sprzęt | Intel Core i7-7740X (4 rdzenie, 8 wątków, 4,3 GHz), 64 GB RAM, dyski SSD (ADATA SX6000PNP 477 GB, ADATA SU800 954 GB), Windows 10 Pro 22H2, 64-bit. |

**Ziarno losowości.** Ziarno jest jedno, zapisane w konfiguracji i ustawiane w jednym miejscu dla wszystkich bibliotek.

**Determinizm.** Przygotowanie danych i B0 nie zawierają losowości, więc te same pliki wejściowe dają ten sam wynik. Model z losowością dostanie ziarno z konfiguracji, a jego determinizm zostanie sprawdzony testem. Wyniki obliczeń zmiennoprzecinkowych mogą się różnić na dalszych miejscach po przecinku między procesorami i wersjami bibliotek, dlatego każde uruchomienie zapisuje wersje bibliotek i platformę.

**Zależności zewnętrzne.**

| Źródło | Ryzyko | Zabezpieczenie |
| --- | --- | --- |
| 17Lands (pliki gier) | zmiana adresów (zdarzyło się już raz) albo podmiana pliku przez dostawcę | adres w konfiguracji; manifest z datą pobrania i SHA-256 każdego pliku; polecenie `--verify` sprawdza, czy lokalne pliki są tymi samymi, z których powstały wyniki; zagregowana tabela Y wystarcza do dalszej pracy |
| Scryfall (daty premier, później karty) | zmiany danych kart po premierze | data pobrania zapisywana przy danych; daty premier można nadpisać w `config/sets.yaml` |

## C. Kontrola wersji i śledzenie eksperymentów

**Commity.** Commity mają opisowe komunikaty po polsku, a większe zmiany metody (np. definicja Y, nowy model, nowy wariant eksperymentu) trafiają do osobnych commitów. Zmiany trafiają przez pull requesty do gałęzi `main`, więc historia pokazuje, kiedy i dlaczego zmieniła się metoda.

**Tagi.** Tag `zadanie-NN` oznacza stan oddany jako zadanie. Osobny tag dostaje każdy stan kodu, z którego pochodzi wynik cytowany w pracy, oraz każda decyzja, która według dokumentu 03 (sekcja E) ma zapaść przed treningiem modeli. Tagi pozwalają wykazać, że decyzje zapadły przed zobaczeniem wyników.

**Zapis uruchomień.** Każde uruchomienie `scripts/run_experiment.py` tworzy katalog `reports/runs/<data>_<nazwa>/` z plikami:

| Plik | Zawartość |
| --- | --- |
| `config.yaml` | pełna konfiguracja po rozwinięciu dziedziczenia |
| `run_info.json` | hash commita, gałąź, tag, flaga `dirty`, wersje Pythona i bibliotek, platforma |
| `predictions_sets.csv` | prognoza i błąd dla każdego dodatku testowego |
| `metrics.json` | MAE i RMSE tempa formatu, MAE względem Y_all |

Flaga `dirty` jest ustawiana, gdy w kodzie lub konfiguracji są niezacommitowane zmiany. Do pracy trafiają tylko uruchomienia z `dirty: false`, więc każdy wynik da się odtworzyć poleceniem `git checkout <commit>` i ponownym uruchomieniem z zapisanym plikiem `config.yaml`. Skrypt `summarize_runs.py` zbiera wszystkie uruchomienia w jedną tabelę (nazwa, model, podzbiór, schemat ewaluacji, commit, metryki). Tabela pokazuje też, ile wariantów sprawdzono przed podaniem wyniku. Uruchomienia cytowane w pracy są dodawane do repozytorium jawnie, a pozostałe zostają lokalnie.

## D. Konfiguracja i zarządzanie eksperymentami

Konfiguracja jest w plikach YAML. Plik bazowy zawiera elementy stałe z dokumentu 03 (sekcja C): ścieżki, definicję Y (typ wydarzenia, próg 1000 gier), seed, schemat ewaluacji. Każdy eksperyment ma osobny plik, który dziedziczy konfigurację bazową i zawiera tylko elementy zmienne: model z parametrami, podzbiór dodatków i ewentualnie schemat ewaluacji. Lista dodatków z parami i oznaczeniem dodatków nietypowych (HBG, SIR, PIO, MH3) jest w osobnym pliku, więc podzbiory z dokumentu 03 wybiera się nazwą.

Skrypty przyjmują tylko ścieżkę do pliku konfiguracyjnego. Model powstaje z konfiguracji, a wszystkie modele mają te same podziały, tę samą definicję Y(s) i te same metryki.

Wybrałem YAML zamiast samych argumentów wiersza poleceń, bo konfiguracja eksperymentu ma wiele wartości (ścieżki, definicja Y, model, podzbiór, schemat ewaluacji), a plik można zapisać razem z wynikiem i porównać poleceniem `git diff`.

## E. Dokumentacja

`README.md` opisuje cel i pytania badawcze, strukturę repozytorium, instalację, uruchomienie kolejnych etapów (pobranie danych, przygotowanie, eksperyment, zestawienie), etapy potoku, oczekiwane pliki wynikowe, listę eksperymentów z ich stanem, zasady odtwarzalności oraz miejsce na opis sprzętu. Każdy skrypt ma opis użycia dostępny przez `--help`, a każdy moduł w `src/` ma opis tego, co liczy i w którym miejscu dokumentu 01 lub 03 jest zdefiniowana ta wielkość.

Ścieżka dla czytelnika, który chce odtworzyć wynik: instalacja według README → `pytest` → test dymny na danych syntetycznych → pobranie danych → przygotowanie → uruchomienie `config/experiments/b0_loso.yaml`.
