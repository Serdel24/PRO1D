# Prognozowanie tempa formatu limited w Magic: The Gathering

Repozytorium pracy inżynierskiej (PJATK): **Wykorzystanie metod uczenia maszynowego do przewidywania tempa rozgrywki w formacie limited w grze Magic: The Gathering**. Zawiera kod eksperymentów oraz odpowiedzi na zadania seminarium.

## Cel

Przed premierą nowego dodatku przewidzieć jego tempo, czyli średnią liczbę tur gry w formacie Premier Draft, na podstawie kart ujawnionych przed premierą.

- **RQ1:** czy cechy kart pozwalają przewidzieć tempo formatu dokładniej niż średnia historyczna (B0) i regresja na jednej cesze wybranej z góry (B1)?
- **RQ2:** czy przedpremierowe oceny ekspertów (Draftsim) poprawiają tę prognozę?

Jednostką obserwacji jest para (dodatek s, para kolorów p). Zmienna celu Y(s,p) to średnia `num_turns` z gier 17Lands, a tempo formatu Y(s) to nieważona średnia Y(s,p) po parach dodatku. Metryka główna: MAE tempa formatu w turach, w walidacji leave-one-set-out. Szczegóły: [dok. 01](drafts/01%20Problem%20badawczy%20i%20pytania%20badawcze.md), [dok. 03](drafts/03-architektura-i-plan-eksperymentu.md).

## Struktura repozytorium

```
config/                  konfiguracja YAML
  base.yaml              ścieżki, źródła danych, definicja Y, seed, schemat ewaluacji
  sets.yaml              lista dodatków, pary kolorów, flagi podzbiorów
  experiments/           jeden plik = jeden eksperyment (dziedziczy base.yaml przez `extends`)
data/
  raw/                   surowe pliki 17Lands i Scryfall (poza Gitem, pobierane skryptem)
  processed/             tabele pośrednie: Y(s,p), Y(s), metadane dodatków, cechy (poza Gitem)
  manifest/17lands.csv   adres, data pobrania i SHA-256 każdego surowego pliku (w Gicie)
src/                     moduły wielokrotnego użytku, bez ścieżek i parametrów na sztywno
  data/                  lista dodatków, pobieranie, zmienna celu, metadane Scryfall
  features/              cechy kart X(s,p) (zadanie 6)
  modeling/              B0, B1, LightGBM
  evaluation/            podziały LOSO i czasowe, pętla zewnętrzna, metryki
  utils/                 set_seed, zapis uruchomień
scripts/                 cienkie punkty wejścia, każdy z argumentem --config
notebooks/               tylko eksploracja i wykresy (zasady w notebooks/README.md)
models/                  lokalne kopie modeli (poza Gitem; model odtwarza się z configu i commita)
reports/runs/            wyniki uruchomień: config, commit, prognozy, metryki
reports/figures/         wykresy do pracy
tests/                   testy jednostkowe (pytest)
drafts/, docs/           odpowiedzi na zadania seminarium (.md robocze, .docx do oddania)
```

## Instalacja

Wymagany Python 3.11. Wersje bibliotek są przypięte w `requirements.txt`.

```bash
git clone https://github.com/Serdel24/PRO1D.git && cd PRO1D
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .                   # udostępnia pakiet src skryptom
pytest                             # testy jednostkowe, kilka sekund
```

## Uruchomienie

Każdy etap to jedno polecenie z plikiem konfiguracyjnym. Etap zapisuje wynik do pliku, a następny czyta tylko ten plik.

| Etap | Polecenie | Wynik |
| --- | --- | --- |
| 1. Pobranie danych | `python scripts/download_data.py --config config/base.yaml` | `data/raw/17lands/*.csv.gz`, wpisy w `data/manifest/17lands.csv` |
| 2. Przygotowanie | `python scripts/prepare_data.py --config config/base.yaml` | `data/processed/targets_pairs.csv`, `targets_sets.csv`, `sets.csv` |
| 3. Cechy kart | `python scripts/build_features.py --config config/base.yaml` | `data/processed/features_*.parquet` (zadanie 6, jeszcze niezaimplementowane) |
| 4. Eksperyment | `python scripts/run_experiment.py --config config/experiments/b0_loso.yaml` | `reports/runs/<data>_<nazwa>/` |
| 5. Zestawienie | `python scripts/summarize_runs.py --config config/base.yaml` | tabela wszystkich uruchomień z commitami i metrykami |

Sprawdzenie, czy lokalne pliki są tymi samymi, z których powstały wyniki: `python scripts/download_data.py --config config/base.yaml --verify`.

**Test dymny bez pobierania danych.** Cały potok (etapy 2, 4 i 5) można sprawdzić na syntetycznych plikach w formacie 17Lands, zapisywanych osobno w `data/synthetic/`:

```bash
C=config/experiments/smoke_synthetic.yaml
python scripts/make_synthetic_data.py --config $C
python scripts/prepare_data.py --config $C --skip-scryfall
python scripts/run_experiment.py --config $C
```

## Etapy potoku

1. **Dane** (`src/data/download.py`): pliki gier 17Lands dla dodatków z `config/sets.yaml`; dla każdego pliku zapisywana jest data pobrania i suma SHA-256.
2. **Przygotowanie** (`src/data/target.py`): z każdego pliku czytane są tylko 4 kolumny, porcjami. Filtr `event_type` = Premier Draft. Wynik: Y(s,p) z liczbą gier i błędem standardowym, pary poniżej 1000 gier oznaczone jako pominięte, Y(s) jako nieważona średnia par oraz Y_all(s) ze wszystkich gier (tylko sanity check). Daty premier pobierane ze Scryfall do testu czasowego.
3. **Cechy** (`src/features/`, zadanie 6): krzywa many, stworzenia, słowa kluczowe, usuwanie, signpost, liczone z kart w boosterach dodatku.
4. **Model** (`src/modeling/`): B0 (średnia Y(s) dodatków treningowych), B1 (regresja liniowa Y(s) na udziale commonowych stworzeń o koszcie 1–2), LightGBM na poziomie par.
5. **Ewaluacja** (`src/evaluation/`): ta sama pętla zewnętrzna dla wszystkich modeli: leave-one-set-out albo test czasowy (tylko wcześniejsze dodatki, co najmniej 10). Wszystko, co się dopasowuje, jest dopasowywane wewnątrz pętli.

## Oczekiwane wyniki

Każde uruchomienie tworzy katalog `reports/runs/<RRRR-MM-DD_HHMMSS>_<nazwa>/`:

| Plik | Zawartość |
| --- | --- |
| `config.yaml` | pełna konfiguracja po rozwinięciu `extends` |
| `run_info.json` | commit, gałąź, tag, czy kod miał niezacommitowane zmiany, wersje Pythona i bibliotek, platforma |
| `predictions_sets.csv` | dla każdego dodatku testowego: Y(s), Y_all(s), prognoza, błąd bezwzględny, liczba dodatków treningowych |
| `predictions_pairs.csv` | prognozy par (tylko modele na poziomie par) |
| `metrics.json` | MAE i RMSE tempa formatu, MAE względem Y_all; dla modeli par także MAE par i średnia korelacja Spearmana w dodatku |

Wartości odniesienia: średnia `num_turns` ze wszystkich gier dodatku, czyli Y_all(s), mieści się w przybliżeniu w przedziale 8–10 tur. Nie jest to Y(s), czyli nieważona średnia po parach, choć można się spodziewać podobnego zakresu. Rozrzut między dodatkami jest niewielki, więc wynik ocenia się przez porównanie z B0 i B1, a nie sam błąd.

## Eksperymenty

| Plik | Model | Podzbiór | Ewaluacja | Stan |
| --- | --- | --- | --- | --- |
| `b0_loso.yaml` | B0 | wszystkie | LOSO | działa |
| `b0_loso_without_atypical.yaml` | B0 | bez HBG, SIR, PIO, MH3 | LOSO | działa |
| `b0_temporal.yaml` | B0 | wszystkie | test czasowy | działa (wymaga dat premier) |
| `b1_loso.yaml` | B1 | wszystkie | LOSO | czeka na cechy (zad. 6) |
| `lgbm_loso.yaml` | LightGBM | wszystkie | LOSO | zalążek, strojenie w zad. 8 |
| `smoke_synthetic.yaml` | B0 | dane syntetyczne | LOSO | test dymny |

Nowy wariant eksperymentu to nowy plik w `config/experiments/`, a nie zmiana kodu.

## Odtwarzalność

- **Ziarno:** `seed` w `config/base.yaml`; `src/utils/seed.py::set_seed` ustawia `random`, NumPy i `PYTHONHASHSEED`, LightGBM dostaje je jako `random_state`.
- **Determinizm LightGBM:** `deterministic: true`, `force_row_wise: true`, `n_jobs: 1` (test `tests/test_evaluation.py`).
- **Dane zewnętrzne:** 17Lands (CC BY 4.0) i Scryfall. Surowe pliki nie są w repozytorium; manifest zapisuje datę pobrania i sumę kontrolną, a zagregowana tabela Y pozwala pracować dalej, nawet gdy pliki źródłowe zmienią adres.
- **Kod a wynik:** `run_info.json` zapisuje commit, a uruchomienie z niezacommitowanymi zmianami w kodzie lub konfiguracji jest oznaczone `dirty: true`. Do pracy trafiają tylko wyniki z `dirty: false`.
- **Tagi:** `zadanie-NN` przy każdym oddanym zadaniu oraz tagi stanów, na których opiera się wynik, np. `cechy-zamrozone` (reguły regex i grupy cech), `progi-h1-h2` (progi hipotez przed treningiem modeli na cechach kart), `v1.0-wyniki` (wyniki w pracy).
- **Zapisywanie wyników do repozytorium:** `reports/runs/` jest ignorowany, a uruchomienia cytowane w pracy dodaje się jawnie: `git add -f reports/runs/<uruchomienie>`.

## Sprzęt

Do uzupełnienia po wyborze komputera do obliczeń (CPU, liczba rdzeni, RAM, system). GPU nie jest potrzebne: modele uczą się na około 300 obserwacjach. `run_info.json` zapisuje platformę każdego uruchomienia automatycznie.

| Element | Wartość |
| --- | --- |
| CPU | _do uzupełnienia_ |
| RAM | _do uzupełnienia_ |
| GPU | nie jest używane |
| System | _do uzupełnienia_ |

## Dokumenty seminarium

| Zadanie | Wersja robocza | Do oddania |
| --- | --- | --- |
| 01 Problem badawczy i pytania badawcze | [drafts](drafts/01%20Problem%20badawczy%20i%20pytania%20badawcze.md) | [docx](docs/01%20Problem%20badawczy%20i%20pytania%20badawcze.docx) |
| 02 Przegląd literatury | [drafts](drafts/02-przeglad-literatury.md) | [docx](docs/02-przeglad-literatury.docx) |
| 03 Architektura i plan eksperymentu | [drafts](drafts/03-architektura-i-plan-eksperymentu.md) | [docx](docs/03-architektura-i-plan-eksperymentu.docx) |
| 04 Odtwarzalność i organizacja kodu | [drafts](drafts/04-odtwarzalnosc-i-organizacja-kodu.md) | [docx](docs/04-odtwarzalnosc-i-organizacja-kodu.docx) |
| Dodatki w analizie | [drafts](drafts/dodatki-w-analizie.md) | |

## Licencje danych

17Lands: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Scryfall: dane udostępniane bezpłatnie w ramach Fan Content Policy Wizards of the Coast. Oceny Draftsim nie są publikowane w repozytorium, tylko cechy z nich wyliczone i adresy snapshotów.
