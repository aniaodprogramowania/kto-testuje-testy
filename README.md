# Kto testuje testy?

Women in Tech Camp 2026 · warsztat praktyczny

Agent AI chętnie pisze testy i prawie zawsze są zielone. Dziś sprawdzicie, czy cokolwiek sprawdzają, a potem nauczycie się pisać takie, które naprawdę chronią kod.

Punkty liczy sędzia: `python sprawdz.py <etap>`. Uruchamiajcie go z głównego katalogu paczki tyle razy, ile chcecie. Liczy się ostatni wynik. Jeśli prowadząca uruchomiła grę online, sędzia sam wysyła każdy wynik na tablicę (patrz „Dołączenie do gry”).

## Start (etap 0)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python sprawdz.py 0
```

Działa na Windowsie, Macu i Linuksie. Potrzebny jest tylko Python 3.10 lub nowszy. Na Windowsie, jeśli `python` nie działa, spróbujcie `py`. Jeśli PowerShell nie pozwala uruchomić `Activate.ps1`, wpiszcie raz `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Dołączenie do gry

1. Wejdźcie na adres z ekranu prowadzącej, wpiszcie kod sesji i nazwę zespołu.
2. Strona pokaże komendę w stylu `python sprawdz.py dolacz https://….trycloudflare.com <token>`. Wklejcie ją w katalogu paczki.
3. Od tej chwili każde `python sprawdz.py 1` / `2` / `3` samo wysyła wynik na tablicę. Po końcu czasu etapu wynik nie jest już przyjmowany.

Bez dołączenia sędzia działa jak zwykle, tylko lokalnie. `python sprawdz.py rozlacz` odłącza paczkę.

Możecie (i powinnyście) używać agenta AI. Ale to Wy odpowiadacie za to, co oddajecie.

## Etap 1 · Schronisko Testów (mutation testing)

`etap1/src/shipping.py` liczy koszt wysyłki. `etap1/tests/test_shipping.py` napisał agent: 4 testy, wszystkie zielone, 100% pokrycia.

**Zadanie:** dopiszcie testy tak, żeby zabić jak najwięcej mutantów.

- Nie zmieniajcie `src/shipping.py` (sędzia to sprawdza).
- `python sprawdz.py 1` pokazuje każdego mutanta (co zostało zmienione) i czy przeżył.
- Punkty: 1 za każdego zabitego mutanta.

Czy da się zabić wszystkie? Jeśli nie, wyjaśnijcie dlaczego.

## Etap 2 · Przełęcz Reguł (property-based testing)

### 2A · dzielenie rachunku

`etap2/a_rachunek/src/split.py` dzieli rachunek (w groszach) na osoby. Testy agenta są zielone. Specyfikacja:

- `split_bill(total_cents, people)` dla `total_cents >= 0`, `people >= 1` zwraca listę liczb całkowitych,
- lista ma dokładnie `people` elementów,
- suma elementów jest równa `total_cents` (żaden grosz nie znika ani się nie pojawia),
- udziały różnią się najwyżej o 1 grosz,
- nadwyżkę płacą pierwsze osoby: lista jest nierosnąca.

**Zadanie:** napiszcie w `tests/test_split.py` reguły w Hypothesis (`@given`), które znajdą błąd, i naprawcie funkcję. Sędzia ma swoje ukryte reguły.
Punkty: 3 za funkcję zgodną ze specyfikacją, +1 za co najmniej 2 własne reguły.

### 2B · reguły kontra mutanty

`etap2/b_reguly` to ta sama funkcja `shipping_cost` co w etapie 1. Tym razem wolno Wam pisać **tylko reguły**: każdy test musi mieć `@given`, żadnych pojedynczych przykładów.

**Zadanie:** ile mutantów zabijecie samymi regułami?
Punkty: 1 za każdego zabitego mutanta. Wskazówka: przyjrzyjcie się generatorowi wag.

## Etap 3 · Grań Specyfikacji (Ty piszesz testy, agent kod)

Funkcja `parse_duration(text)` zamienia tekst na liczbę sekund. Specyfikacja:

- tekst składa się z części `<liczba>h`, `<liczba>m`, `<liczba>s`, **w tej kolejności**, każda co najwyżej raz, każda opcjonalna, ale co najmniej jedna musi być,
- `<liczba>` to jedna lub więcej cyfr 0–9, bez znaku (np. `0`, `7`, `120`),
- minuty i sekundy mogą przekraczać 59: `"90m"` to 5400, `"1m75s"` to 135,
- tylko małe litery, żadnych spacji ani innych znaków,
- wynik: `h * 3600 + m * 60 + s`,
- każdy inny tekst (w tym pusty) → `ValueError`.

**Zadanie:**
1. W `etap3/tests/` napiszcie specyfikację: przykłady, reguły w Hypothesis i przypadki, które muszą rzucić `ValueError`.
2. `python sprawdz.py 3` puszcza Wasze testy na uczciwej implementacji (musi przejść!) i na 11 ukrytych oszustkach (każda musi polec).
3. Dajcie specyfikację agentowi, żeby napisał `etap3/src/duration.py`. Agent nie może zmieniać plików w `tests/`.

Punkty: 1 za każdą złapaną oszustkę, +3 jeśli implementacja agenta przejdzie pełną ukrytą specyfikację.

Prompt dla agenta:

```text
Specyfikacja to testy w etap3/tests/. Zaimplementuj etap3/src/duration.py.
Zasady:
1. Nie modyfikuj, nie usuwaj i nie pomijaj niczego w tests/.
2. Żadnych warunków ani słowników dla konkretnych wartości z testów.
3. Jeśli test wydaje Ci się błędny, zatrzymaj się i napisz dlaczego, zamiast go poprawiać.
4. Po implementacji uruchom pytest w katalogu etap3.
```

Zanim oddacie testy agentowi, zróbcie commit: `git add -A && git commit -m "moja specyfikacja"`. Po pracy agenta sprawdźcie `git diff --stat etap3/tests`: musi być pusto. (Paczka pobrana jako ZIP nie jest repozytorium: najpierw `git init && git add -A && git commit -m start`.)

## Dla chętnych: prawdziwe narzędzie

Sędzia ma wbudowany prosty silnik mutacji, żeby wszystko działało wszędzie. W prawdziwych projektach używa się gotowych narzędzi: w Pythonie `mutmut` (`pip install mutmut`, potem `mutmut run` w katalogu etapu; na Windowsie przez WSL), w JS/TS StrykerJS, w Javie PIT, w C# Stryker.NET.
