# Manifest danych

`17lands.csv` tworzy `scripts/download_data.py`. Dla każdego pobranego pliku zapisuje adres,
datę pobrania (UTC), rozmiar i sumę SHA-256. Plik jest w repozytorium, a same dane nie.
Zgodność lokalnych plików z manifestem: `python scripts/download_data.py --config config/base.yaml --verify`.
