# Dodatki w analizie

Do analizy wchodzą 33 z 36 dodatków z danymi Premier Draft w 17Lands (stan na 12.12.2026): 28 z 10 parami i 5 z 5 parami. Daje to maksymalnie 305 obserwacji przed progiem 1000 gier na parę.

## Reguły wyboru

- Wchodzą dodatki, których archetypy opierają się na parach kolorów.
- P(s), czyli pary dodatku s, to pary wspierane jako archetypy (z dwukolorowym signpostem). W większości dodatków jest ich 10, w pięciu dodatkach 5.
- Wykluczone są dodatki z archetypami trójkolorowymi oraz cube'y (nie mają własnej listy kart ani boosterów).
- Dodatki nietypowe (HBG, SIR, PIO, MH3) wchodzą do analizy głównej, a wyniki są pokazywane także bez nich (analiza wrażliwości). HBG ma mechaniki tylko cyfrowe, SIR i PIO to zestawy przedruków tylko na Arenę, a MH3 ma wyraźnie wyższy poziom mocy kart niż zwykłe dodatki. W każdym z nich cechy kart mogą znaczyć coś innego niż w zwykłych dodatkach.
- Test czasowy (rolling origin) obejmuje każdy dodatek, przed którym wyszło co najmniej 10 dodatków z analizy, czyli obecnie wszystkie od SIR (2023). Każdy z nich jest prognozowany modelem uczonym tylko na wcześniejszych dodatkach.

## Dodatki w analizie (33)

| Kod | Dodatek | Rok | Pary w analizie | Uwagi |
| --- | --- | --- | --- | --- |
| KHM | Kaldheim | 2021 | 10 |  |
| STX | Strixhaven: School of Mages | 2021 | 5: WB, UR, BG, RW, GU | uczelnie (Silverquill, Prismari, Witherbloom, Lorehold, Quandrix) |
| AFR | Adventures in the Forgotten Realms | 2021 | 10 |  |
| MID | Innistrad: Midnight Hunt | 2021 | 10 |  |
| VOW | Innistrad: Crimson Vow | 2021 | 10 |  |
| NEO | Kamigawa: Neon Dynasty | 2022 | 10 |  |
| HBG | Alchemy Horizons: Baldur's Gate | 2022 | 10 | tylko na Arenę, karty cyfrowe; analiza wrażliwości |
| DMU | Dominaria United | 2022 | 10 |  |
| BRO | The Brothers' War | 2022 | 10 |  |
| ONE | Phyrexia: All Will Be One | 2023 | 10 |  |
| SIR | Shadows over Innistrad Remastered | 2023 | 10 | powtórka, tylko na Arenę; analiza wrażliwości |
| MOM | March of the Machine | 2023 | 10 |  |
| LTR | The Lord of the Rings: Tales of Middle-earth | 2023 | 10 |  |
| WOE | Wilds of Eldraine | 2023 | 10 |  |
| LCI | The Lost Caverns of Ixalan | 2023 | 10 |  |
| MKM | Murders at Karlov Manor | 2024 | 10 |  |
| OTJ | Outlaws of Thunder Junction | 2024 | 10 |  |
| MH3 | Modern Horizons 3 | 2024 | 10 |  |
| BLB | Bloomburrow | 2024 | 10 |  |
| DSK | Duskmourn: House of Horror | 2024 | 10 |  |
| FDN | Foundations | 2024 | 10 |  |
| PIO | Pioneer Masters | 2024 | 10 (do potwierdzenia) | powtórka, tylko na Arenę; analiza wrażliwości |
| DFT | Aetherdrift | 2025 | 10 |  |
| FIN | Final Fantasy | 2025 | 10 |  |
| EOE | Edge of Eternities | 2025 | 10 |  |
| TLA | Avatar: The Last Airbender | 2025 | 10 |  |
| ECL | Lorwyn Eclipsed | 2026 | 5: WU, GW, BG, UR, BR | plemiona (Merfolk, Kithkin, Elves, Elementals, Goblins); dodatkowy archetyp vivid bez stałej pary |
| TMT | Teenage Mutant Ninja Turtles | 2026 | 5: WB, RW, UR, GU, BG | te same pary co STX i SOS |
| SOS | Secrets of Strixhaven | 2026 | 5: WB, UR, BG, RW, GU | uczelnie jak w STX; converge jako wielokolorowy wariant bez stałej pary |
| MSH | Marvel Super Heroes | 2026 | 10 |  |
| HOB | The Hobbit | 2026 | 5: WU, RW, GU, BR, BG | Humans, Dwarves, Elves, Goblins, Ferocious |
| FRA | Reality Fracture | 2026 | 10 |  |
| TRK | Star Trek | 2026 | 10 | w 17Lands jako PremierDraftCombined, nie PremierDraft (do sprawdzenia) |

## Wykluczone

| Kod | Dodatek | Powód |
| --- | --- | --- |
| SNC | Streets of New Capenna (2022) | archetypy trójkolorowe (rodziny) |
| KTK | Khans of Tarkir (powtórka na Arenie) | archetypy trójkolorowe (klany) |
| TDM | Tarkir: Dragonstorm (2025) | archetypy trójkolorowe (klany) |
| — | Powered Cube | cube, nie dodatek |

## Do zrobienia

- [ ] Potwierdzić liczbę par w SIR i PIO.
- [ ] Ponownie policzyć pokrycie snapshotami Draftsim dla 33 dodatków (było 18 z 35).
- [ ] Po ustaleniu liczb poprawić „35” i „350” w dok. 01, 02, 03, w kluczowych decyzjach i w notatce o ryzykach.
- [ ] Sprawdzić, czym w TRK zestaw PremierDraftCombined różni się od zwykłego PremierDraft i jakie wartości ma w nim kolumna `event_type`.

- [ ] Przy ładowaniu danych (zad. 5) sprawdzić, czy kolumna `main_colors` w 17Lands ma zawsze kolejność WUBRG (TODO w `src/data/sets.py`).

## Źródła

- [Katalog publicznych danych 17Lands](https://www.17lands.com/api/public_datasets)
- [STX i SOS: przegląd draftu SOS, magic.gg](https://magic.gg/news/secrets-of-strixhaven-draft-overview-the-secret-is-out)
- [ECL: przegląd draftu, magic.gg](https://magic.gg/news/lorwyn-eclipsed-draft-overview)
- [TMT: archetypy, MTG Zone](https://mtgazone.com/teenage-mutant-ninja-turtles-tmt-limited-archetypes-guide-and-example-decks/)
- [HOB: archetypy, MTG Zone](https://mtgazone.com/the-hobbit-hob-limited-archetypes-guide-and-example-decks/)
- [TLA: archetypy, MTG Zone](https://mtgazone.com/the-last-airbender-tla-limited-archetypes-guide-and-example-decks/)
- [MSH: archetypy, MTG Zone](https://mtgazone.com/?p=262613)
- [FRA: archetypy, MTG Zone](https://mtgazone.com/reality-fracture-fra-limited-archetypes-guide-and-example-decks/)
- HBG: 10 par, informacja od autora pracy
- [TRK: archetypy, MTG Zone](https://mtgazone.com/star-trek-trk-limited-archetypes-guide-and-example-decks/)
