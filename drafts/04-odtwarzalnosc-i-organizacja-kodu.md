# Zadanie 4: Odtwarzalność i organizacja kodu

**Temat pracy:** Wykorzystanie metod uczenia maszynowego do przewidywania tempa rozgrywki w formatach limited w grze Magic: The Gathering.

**Repozytorium:** https://github.com/Serdel24/PRO1D (Git, gałąź `main`). Instrukcja instalacji i uruchomienia jest w pliku `README.md`.

## A. Struktura repozytorium i modułowość

Struktura odpowiada potokowi z dokumentu 03 (sekcja C): dane → przygotowanie → cechy → model → ewaluacja. Kod jest pogrupowany według etapów potoku, a nie według numerów zadań seminarium.

| Katalog | Zawartość | W Gicie |
| --- | --- | --- |
| `config/` | `base.yaml` (ścieżki, źródła, definicja Y, seed), `sets.yaml` (33 dodatki, pary, flagi), `experiments/` (plik na eksperyment) | tak |
| `data/raw/` | surowe pliki 17Lands i Scryfall | nie, pobierane skryptem |
| `data/processed/` | Y(s,p), Y(s), metadane dodatków, cechy | nie, odtwarzane skryptem |
| `data/manifest/` | adres, data pobrania i SHA-256 każdego surowego pliku | tak |
| `src/` | moduły: `data`, `features`, `modeling`, `evaluation`, `utils` | tak |
| `scripts/` | punkty wejścia, każdy z argumentem `--config` | tak |
| `models/` | lokalne kopie modeli | nie, model odtwarza się z konfiguracji i commita |
| `notebooks/` | tylko eksploracja i wykresy | tak |
| `reports/` | `runs/` (wyniki uruchomień), `figures/` | tylko uruchomienia cytowane w pracy |
| `tests/` | testy jednostkowe (pytest) | tak |
| `drafts/`, `docs/` | odpowiedzi na zadania seminarium (.md robocze, .docx do oddania) | tak |

**Moduły i skrypty.** Logika jest w `src/`, a skrypty w `scripts/` tylko wczytują konfigurację, wywołują funkcje z `src/` i zapisują wynik. Ta sama funkcja liczy więc zmienną celu w skrypcie, w teście i w notatniku. Najważniejsze moduły:

| Moduł | Odpowiedzialność |
| --- | --- |
| `src/data/sets.py` | lista dodatków i par kolorów, normalizacja kolorów do kolejności WUBRG, wybór podzbioru |
| `src/data/download.py` | pobieranie plików 17Lands, manifest, weryfikacja sum kontrolnych |
| `src/data/target.py` | Y(s,p) z filtrem Premier Draft i progiem 1000 gier, Y(s) jako nieważona średnia par, Y_all(s) jako sanity check |
| `src/features/` | cechy kart X(s,p) (zadanie 6) |
| `src/modeling/` | B0, B1, LightGBM; jedna funkcja `build_model` tworzy model z konfiguracji |
| `src/evaluation/` | podziały leave-one-set-out i czasowe, pętla zewnętrzna wspólna dla wszystkich modeli, metryki |
| `src/utils/` | `set_seed`, zapis uruchomień |

**Brak ścieżek na sztywno i ukrytych zależności.** Wszystkie ścieżki są w `config/base.yaml`, względne wobec katalogu repozytorium, i zamieniane na absolutne w jednym miejscu (`src/paths.py`). Każdy etap czyta tylko plik zapisany przez poprzedni, więc nie ma kroków przetwarzania wykonywanych ręcznie albo tylko w notatniku. Zasada dla notatników jest zapisana w `notebooks/README.md`: notatnik czyta gotowe tabele i rysuje wykresy, ale nie tworzy danych, z których korzysta model.

**Stan na zadanie 4.** Działa pobieranie danych, przygotowanie zmiennej celu, pętla ewaluacji i B0. B1 ma gotowy kod, ale czeka na tabelę cech (zadanie 6). LightGBM ma gotową konfigurację z ustawieniami determinizmu, a siatka i strojenie powstaną w zadaniu 8. Potok sprawdza test dymny na syntetycznych plikach w formacie 17Lands (`config/experiments/smoke_synthetic.yaml`) oraz 10 testów jednostkowych, m.in. czy Y(s) jest średnią par, a nie gier, czy B0 w leave-one-set-out daje średnią pozostałych dodatków i czy test czasowy używa tylko wcześniejszych dodatków.

## B. Środowisko i zależności

| Element | Ustalenie |
| --- | --- |
| Python | 3.11 (sprawdzone na 3.11.18), zapisane w `pyproject.toml` |
| Biblioteki | `requirements.txt` z dokładnymi wersjami: numpy 2.4.6, pandas 3.1.2, pyarrow 26.0.1, scipy 1.17.1, scikit-learn 1.9.1, lightgbm 4.7.0, pyyaml 6.0.4, requests 2.34.2, pytest 9.2.0 |
| Instalacja | środowisko `venv`, `pip install -r requirements.txt`, `pip install -e .` |
| Sprzęt | do uzupełnienia po wyborze komputera do obliczeń (CPU, RAM, system); GPU nie jest potrzebne, bo modele uczą się na około 300 obserwacjach, a cały zestaw eksperymentów szacunkowo zajmuje 1–2 godziny na jednym rdzeniu (dok. 03, sekcja F). Zapasowo Google Colab. |

**Ziarno losowości.** Ziarno jest jedno, zapisane w `config/base.yaml` (`seed: 42`). Funkcja `set_seed` ustawia je dla modułu `random`, NumPy i `PYTHONHASHSEED`, a do LightGBM trafia jako `random_state`. Losowość potrzebna w eksperymentach, np. 10 losowań w wariancie kontrolnym testu czasowego (dok. 03, sekcja E), korzysta z generatora zwracanego przez `set_seed`, przekazywanego jawnie.

**Determinizm.** B0, B1 i elastic net są deterministyczne. W LightGBM wyniki mogą się różnić między uruchomieniami przez obliczenia wielowątkowe, dlatego konfiguracja ustawia `deterministic: true`, `force_row_wise: true` i jeden wątek. Test `test_lgbm_is_deterministic` sprawdza, że dwa uruchomienia dają identyczne prognozy. Determinizm jest gwarantowany na tym samym sprzęcie i przy tych samych wersjach bibliotek; na innym procesorze wyniki mogą się różnić na dalszych miejscach po przecinku, dlatego każde uruchomienie zapisuje wersje bibliotek i platformę.

**Zależności zewnętrzne.**

| Źródło | Ryzyko | Zabezpieczenie |
| --- | --- | --- |
| 17Lands (pliki gier, CC BY 4.0) | zmiana adresów (zdarzyło się już raz) albo podmiana pliku przez dostawcę | adres w konfiguracji; manifest z datą pobrania i SHA-256 każdego pliku; polecenie `--verify` sprawdza, czy lokalne pliki są tymi samymi, z których powstały wyniki; zagregowana tabela Y wystarcza do dalszej pracy |
| Scryfall (daty premier, później karty) | zmiany danych kart po premierze | data pobrania zapisywana przy danych; daty premier można nadpisać w `config/sets.yaml` |
| Draftsim przez Internet Archive | zmiana struktury snapshotów | adresy snapshotów w repozytorium, same oceny poza nim (licencja) |

## C. Kontrola wersji i śledzenie eksperymentów

**Commity.** Jeden commit to jedna logiczna zmiana opisana po polsku (np. „Dodaj zmienną celu Y(s,p) z progiem 1000 gier”). Zmiany trafiają przez pull requesty do gałęzi `main`, więc historia pokazuje, kiedy i dlaczego zmieniła się metoda.

**Tagi.** Tag `zadanie-NN` oznacza stan oddany jako zadanie. Osobne tagi oznaczają stany, na których opiera się wynik: `cechy-zamrozone` (reguły regex i grupy cech przed treningiem), `progi-h1-h2` (progi hipotez po policzeniu B0 i B1, przed treningiem modeli na cechach kart, dok. 03, sekcja E) i `v1.0-wyniki` (wyniki w pracy). Tagi pozwalają wykazać, że decyzje zapadły przed zobaczeniem wyników.

**Zapis uruchomień.** Każde uruchomienie `scripts/run_experiment.py` tworzy katalog `reports/runs/<data>_<nazwa>/` z plikami:

| Plik | Zawartość |
| --- | --- |
| `config.yaml` | pełna konfiguracja po rozwinięciu dziedziczenia |
| `run_info.json` | hash commita, gałąź, tag, flaga `dirty`, wersje Pythona i bibliotek, platforma |
| `predictions_sets.csv`, `predictions_pairs.csv` | prognoza i błąd dla każdego dodatku testowego (i każdej pary) |
| `metrics.json` | MAE i RMSE tempa formatu, MAE względem Y_all, dla modeli par MAE par i korelacja Spearmana |

Flaga `dirty` jest ustawiana, gdy w kodzie lub konfiguracji są niezacommitowane zmiany. Do pracy trafiają tylko uruchomienia z `dirty: false`, więc każdy wynik da się odtworzyć poleceniem `git checkout <commit>` i ponownym uruchomieniem z zapisanym plikiem `config.yaml`. Skrypt `summarize_runs.py` zbiera wszystkie uruchomienia w jedną tabelę (nazwa, model, podzbiór, schemat ewaluacji, commit, metryki). Tabela pokazuje też, ile wariantów sprawdzono przed podaniem wyniku, czego wymaga dokument 03 (sekcja E, ochrona przed zawyżeniem wyników). Uruchomienia cytowane w pracy są dodawane do repozytorium jawnie, a pozostałe zostają lokalnie.

Zamiast narzędzia typu MLflow wybrałem zapis do plików. Przy kilkudziesięciu uruchomieniach i jednej osobie wystarcza, a wyniki leżą obok kodu w tym samym repozytorium i promotor może je przejrzeć bez dodatkowej usługi.

## D. Konfiguracja i zarządzanie eksperymentami

Konfiguracja jest w plikach YAML. Plik `config/base.yaml` zawiera elementy stałe z dokumentu 03 (sekcja C): ścieżki, definicję Y (typ wydarzenia, próg 1000 gier), seed, schemat ewaluacji. Plik w `config/experiments/` zaczyna się od `extends: ../base.yaml` i zawiera tylko elementy zmienne: model z hiperparametrami, zestaw cech i podzbiór dodatków. Lista dodatków z parami i flagami (`atypical` dla HBG, SIR, PIO, MH3; `draftsim` dla dodatków ze snapshotem) jest w osobnym pliku `config/sets.yaml`, więc podzbiory z dokumentu 03 wybiera się nazwą (`all`, `without_atypical`, `with_draftsim`).

| Wymaganie | Realizacja |
| --- | --- |
| Brak ręcznej zmiany parametrów w skryptach | skrypty przyjmują tylko `--config`; parametry modelu są w YAML |
| Oddzielenie parametrów od logiki | `build_model` tworzy model z sekcji `model` konfiguracji; kod modelu nie zawiera wartości hiperparametrów |
| Systematyczna zmiana parametrów | siatka strojenia w konfiguracji (`model.tuning.grid`), zapisana przed eksperymentem |
| Kontrolowane porównanie modeli | jedna funkcja `run_outer_loop` dla wszystkich modeli: te same podziały, ta sama definicja Y(s), te same metryki |
| Powtarzalne ponowne uruchomienia | ten sam plik konfiguracyjny i commit dają ten sam wynik (seed, determinizm, manifest danych) |
| Skalowanie projektu eksperymentu | nowy wariant (np. ablacja grupy cech, test czasowy) to nowy plik YAML, bez zmian w kodzie |

Przykład: B0 w analizie głównej, w wariancie bez nietypowych dodatków i w teście czasowym to trzy pliki różniące się jedną linią (`subset` albo `evaluation.scheme`).

Wybrałem YAML zamiast samych argumentów wiersza poleceń, bo konfiguracja eksperymentu ma kilkadziesiąt wartości (hiperparametry, siatka, podzbiór), a plik można zapisać razem z wynikiem i porównać poleceniem `git diff`.

## E. Dokumentacja

`README.md` opisuje cel i pytania badawcze, strukturę repozytorium, instalację, uruchomienie kolejnych etapów (pobranie danych, przygotowanie, cechy, eksperyment, zestawienie), etapy potoku, oczekiwane pliki wynikowe, listę eksperymentów z ich stanem, zasady odtwarzalności oraz miejsce na opis sprzętu. Każdy skrypt ma opis użycia dostępny przez `--help`, a każdy moduł w `src/` ma opis tego, co liczy i w którym miejscu dokumentu 01 lub 03 jest zdefiniowana ta wielkość.

Ścieżka dla czytelnika, który chce odtworzyć wynik: instalacja według README → `pytest` → test dymny na danych syntetycznych → pobranie danych → przygotowanie → uruchomienie `config/experiments/b0_loso.yaml`. Po zadaniu 6 dochodzi budowa cech, a po zadaniu 8 modele na cechach kart, w tej samej strukturze.

**Do uzupełnienia:** parametry komputera, na którym będą liczone eksperymenty (sekcja B i README).
