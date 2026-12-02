#!/usr/bin/env python3
"""Workshop judge for "Kto testuje testy?"."""
import ast
import base64
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zlib

# Force UTF-8 when piped so Windows cp1250 does not crash on symbols.

USAGE = """Kto testuje testy? Sędzia warsztatu.

Użycie (z głównego katalogu paczki):
    python sprawdz.py 0     sprawdzenie środowiska
    python sprawdz.py 1     etap 1: mutation testing
    python sprawdz.py 2     etap 2: property-based testing (2A + 2B)
    python sprawdz.py 3     etap 3: Wasza specyfikacja kontra oszustki

Gra online (jeśli prowadząca ją uruchomiła):
    python sprawdz.py dolacz <ADRES> <TOKEN>   podłącz paczkę do gry (komenda ze strony dołączania)
    python sprawdz.py rozlacz                  odłącz paczkę od gry
Po podłączeniu każdy wynik etapu sam trafia na tablicę. Liczy się ostatni.

Działa na Windowsie, Macu i Linuksie: wystarczy Python 3.10+, pytest i hypothesis.
Ukryte testy i oszukańcze implementacje są zaszyte niżej. Nie zaglądajcie. ;)
"""
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure") and not _s.isatty():
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.abspath(__file__))
_DANE = (
    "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"
)
D = json.loads(zlib.decompress(base64.b64decode("".join(_DANE))).decode())
LINE = "─" * 60


def head(t):
    print(f"\n{LINE}\n {t}\n{LINE}")


LAST_SCORE = {}


def score(etap, pts, extra=""):
    LAST_SCORE["etap"], LAST_SCORE["pts"] = str(etap), int(pts)
    print(f"\n  ★ PUNKTY ZA ETAP {etap}: {pts}  {extra}\n")


# Online game: submit scores to the facilitator's scoreboard.

TEAM_FILE = os.path.join(ROOT, ".druzyna.json")


def api(url, path, payload):
    req = urllib.request.Request(
        url.rstrip("/") + path, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "ktt-sedzia/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except ValueError:
            return {"ok": False, "error": f"serwer odpowiedział błędem {e.code}"}
    except (OSError, ValueError) as e:
        return {"ok": False, "error": f"brak połączenia z serwerem gry ({e.__class__.__name__})", "offline": True}


def team():
    try:
        with open(TEAM_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def dolacz():
    if len(sys.argv) != 4:
        print("  Użycie: python sprawdz.py dolacz <ADRES> <TOKEN>  (skopiuj komendę ze strony dołączania)")
        return
    url, tok = sys.argv[2].rstrip("/"), sys.argv[3]
    if not url.startswith(("http://", "https://")):
        print("  ✗ Adres musi zaczynać się od https:// (skopiuj całą komendę ze strony).")
        return
    d = api(url, "/api/ja", {"team_token": tok})
    if not d.get("ok"):
        print(f"  ✗ Nie udało się dołączyć: {d.get('error')}")
        return
    with open(TEAM_FILE, "w", encoding="utf-8") as f:
        json.dump({"url": url, "team_token": tok, "name": d["name"]}, f, ensure_ascii=False)
    print(f"  ✓ Paczka podłączona do gry jako zespół „{d['name']}”.")
    print("    Od teraz wyniki etapów same trafiają na tablicę. Teraz: python sprawdz.py 0")


def rozlacz():
    if os.path.exists(TEAM_FILE):
        os.remove(TEAM_FILE)
        print("  ✓ Paczka odłączona od gry. Wyniki liczą się już tylko lokalnie.")
    else:
        print("  Paczka nie była podłączona do gry.")


def wyslij(etap, pts, details):
    t = team()
    if not t:
        return
    d = api(t["url"], "/api/wynik", {"team_token": t["team_token"], "etap": etap, "pts": pts,
                                    "details": details[-2000:]})
    if d.get("ok"):
        print(f"  ↑ Wynik wysłany na tablicę jako „{t['name']}”.")
    else:
        print(f"  ✗ Wynik NIE trafił na tablicę: {d.get('error')}")
        if d.get("offline"):
            print("    Sprawdź internet albo zapytaj prowadzącą o nowy adres gry, potem uruchom sędziego ponownie.")


class Tee:
    """Print output and keep a copy for the facilitator."""

    def __init__(self, stream):
        self.stream, self.buf = stream, []

    def write(self, s):
        self.buf.append(s)
        return self.stream.write(s)

    def flush(self):
        self.stream.flush()

    def text(self):
        return "".join(self.buf)


def run(cmd, cwd, env_extra=None, timeout=600):
    env = {**os.environ, **(env_extra or {})}
    try:
        return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None


def pytest(cwd, target="tests", env_extra=None, quick=False):
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", target]
    if quick:
        cmd.insert(4, "-x")
    return run(cmd, cwd, env_extra, timeout=180)


def tail(r, n=15):
    if r is None:
        return "    (przekroczony limit czasu)"
    out = (r.stdout + r.stderr).strip().splitlines()
    return "\n".join("    " + l for l in out[-n:])


def sha(path):
    # Normalize CRLF so Windows clones are not flagged as modified.
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


MUTANTS = [
    ("if weight_kg <= 0:", "if weight_kg < 0:"),
    ("if weight_kg <= 0:", "if weight_kg <= 1:"),
    ('ValueError("weight must be positive")', 'ValueError("XXweight must be positiveXX")'),
    ('ValueError("weight must be positive")', 'ValueError("WEIGHT MUST BE POSITIVE")'),
    ('ValueError("weight must be positive")', "ValueError(None)"),
    ("return 0", "return 1"),
    ("if weight_kg > 10:", "if weight_kg >= 10:"),
    ("if weight_kg > 10:", "if weight_kg > 11:"),
    ("return 25", "return 26"),
    ("10 + weight_kg * 1.5", "10 - weight_kg * 1.5"),
    ("10 + weight_kg * 1.5", "11 + weight_kg * 1.5"),
    ("10 + weight_kg * 1.5", "10 + weight_kg / 1.5"),
    ("10 + weight_kg * 1.5", "10 + weight_kg * 2.5"),
]


def mutate(project):
    """Run the tests against each mutant of src/shipping.py."""
    src_path = os.path.join(project, "src", "shipping.py")
    original = open(src_path, encoding="utf-8").read()
    res = []
    print(f"  … uruchamiam testy na {len(MUTANTS)} mutantach")
    for i, (old, new) in enumerate(MUTANTS, 1):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(os.path.join(project, "tests"), os.path.join(d, "tests"),
                            ignore=shutil.ignore_patterns("__pycache__", ".hypothesis"))
            os.makedirs(os.path.join(d, "src"))
            with open(os.path.join(d, "src", "shipping.py"), "w", encoding="utf-8") as f:
                f.write(original.replace(old, new, 1))
            r = run([sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider",
                     "--hypothesis-seed=0", "tests"], d, {"PYTHONPATH": os.path.join(d, "src")}, timeout=90)
        killed = r is None or r.returncode != 0
        res.append((i, old, new, killed))
    return res


def report_mutants(res):
    killed = sum(1 for *_, k in res if k)
    for i, old, new, k in res:
        mark = "✓ zabity  " if k else "✗ PRZEŻYŁ "
        print(f"  {mark} #{i:<2}  {old}  →  {new}")
    print(f"\n  Zabite: {killed} / {len(res)}   (mutation score {round(100 * killed / len(res))}%)")
    return killed


def etap0():
    head("ETAP 0 · sprawdzenie sprzętu")
    ok = True
    print(f"  Python {platform.python_version()} · {platform.system()}")
    if sys.version_info < (3, 10):
        print("  ✗ Potrzebny Python 3.10 lub nowszy."); ok = False
    for mod in ("pytest", "hypothesis"):
        try:
            __import__(mod); print(f"  ✓ {mod}")
        except ImportError:
            print(f"  ✗ brak {mod}: pip install -r requirements.txt"); ok = False
    print("\n  Wszystko gotowe, ruszamy w góry." if ok else "\n  Popraw braki i uruchom ponownie.")
    t = team()
    if not t:
        print("  · Gra online: paczka niepodłączona (jeśli prowadząca uruchomiła grę, wpiszcie komendę ze strony dołączania).")
    elif ok:
        d = api(t["url"], "/api/gotowa", {"team_token": t["team_token"]})
        if d.get("ok"):
            print(f"  ✓ Gra online: zespół „{t['name']}” zgłoszony jako gotowy.")
        else:
            print(f"  ✗ Gra online: {d.get('error')}")


def etap1():
    head("ETAP 1 · Schronisko Testów")
    p = os.path.join(ROOT, "etap1")
    if sha(os.path.join(p, "src", "shipping.py")) != D["ship_sha"]:
        print("  ✗ Zmieniłyście src/shipping.py. W tym etapie zmieniamy tylko testy. Przywróć oryginał.")
        score(1, 0); return
    r = pytest(p)
    if r is None or r.returncode != 0:
        print("  ✗ Testy nie przechodzą na oryginalnym kodzie. Test, który pada na poprawnym kodzie, nic nie chroni:")
        print(tail(r)); score(1, 0); return
    k = report_mutants(mutate(p))
    score(1, k, "(1 pkt za każdego zabitego mutanta)")


def only_properties(test_dir):
    bad = []
    for fn in os.listdir(test_dir):
        if not (fn.startswith("test") and fn.endswith(".py")):
            continue
        tree = ast.parse(open(os.path.join(test_dir, fn), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                decs = [ast.unparse(d) for d in node.decorator_list]
                if not any("given" in d for d in decs):
                    bad.append(f"{fn}::{node.name}")
    return bad


def etap2():
    head("ETAP 2A · dzielenie rachunku")
    pts = 0
    pa = os.path.join(ROOT, "etap2", "a_rachunek")
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(os.path.join(pa, "src", "split.py"), d)
        os.makedirs(os.path.join(d, "tests"))
        open(os.path.join(d, "tests", "test_ukryte.py"), "w", encoding="utf-8").write(D["split"])
        r = pytest(d, env_extra={"PYTHONPATH": d})
    if r is not None and r.returncode == 0:
        print("  ✓ split_bill spełnia wszystkie ukryte reguły z README."); pts += 3
    else:
        print("  ✗ split_bill łamie co najmniej jedną regułę. Ukryte testy znalazły:")
        print(tail(r, 12))
    own = pytest(pa)
    given_count = sum(open(os.path.join(pa, "tests", f), encoding="utf-8").read().count("@given")
                      for f in os.listdir(os.path.join(pa, "tests")) if f.endswith(".py"))
    print(f"  Wasze testy: {'zielone' if own and own.returncode == 0 else 'CZERWONE'} · reguł (@given): {given_count}")
    if given_count >= 2 and own and own.returncode == 0:
        pts += 1; print("  ✓ +1 za co najmniej 2 własne reguły")

    head("ETAP 2B · reguły kontra mutanty")
    pb = os.path.join(ROOT, "etap2", "b_reguly")
    if sha(os.path.join(pb, "src", "shipping.py")) != D["ship_sha"]:
        print("  ✗ Zmieniłyście src/shipping.py. Przywróć oryginał.")
    else:
        bad = only_properties(os.path.join(pb, "tests"))
        if bad:
            print("  ✗ W 2B liczą się tylko reguły. Te testy nie mają @given:")
            for b in bad:
                print(f"    · {b}")
        else:
            r = pytest(pb)
            if r is None or r.returncode != 0:
                print("  ✗ Reguły nie przechodzą na oryginalnym kodzie (reguła fałszywa?):")
                print(tail(r))
            else:
                pts += report_mutants(mutate(pb))
    score(2, pts, "(2A: 3 + 1 pkt · 2B: 1 pkt za każdego zabitego mutanta)")


def etap3():
    head("ETAP 3 · Grań Specyfikacji")
    p = os.path.join(ROOT, "etap3")
    tests = os.path.join(p, "tests")

    def against(src):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "duration.py"), "w", encoding="utf-8").write(src)
            shutil.copytree(tests, os.path.join(d, "tests"), ignore=shutil.ignore_patterns("__pycache__"))
            return pytest(d, env_extra={"PYTHONPATH": d}, quick=True)

    r = against(D["honest"])
    if r is None or r.returncode != 0:
        print("  ✗ Wasza specyfikacja odrzuca POPRAWNĄ implementację (zgodną z README).")
        print("    Któryś test wymaga czegoś, czego README nie mówi, albo jest błędny:")
        print(tail(r, 12))
        score(3, 0, "(najpierw specyfikacja musi przepuszczać uczciwy kod)"); return
    print("  ✓ Uczciwa implementacja przechodzi Wasze testy.\n")
    caught = 0
    for name, src in D["cheats"].items():
        rr = against(src)
        hit = rr is not None and rr.returncode != 0
        caught += hit
        print(f"  {'✓ złapana ' if hit else '✗ przeszła'}  oszustka: {name}")
    print(f"\n  Złapane oszustki: {caught} / {len(D['cheats'])}")
    pts = caught
    own_src = open(os.path.join(p, "src", "duration.py"), encoding="utf-8").read()
    if "NotImplementedError" in own_src:
        print("  · src/duration.py jeszcze pusty. Dajcie specyfikację agentowi (prompt na ekranie).")
    else:
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "duration.py"), "w", encoding="utf-8").write(own_src)
            os.makedirs(os.path.join(d, "tests"))
            open(os.path.join(d, "tests", "test_ref.py"), "w", encoding="utf-8").write(D["ref"])
            rr = pytest(d, env_extra={"PYTHONPATH": d})
        if rr is not None and rr.returncode == 0:
            print("  ✓ Implementacja agenta przechodzi pełną ukrytą specyfikację: +3"); pts += 3
        else:
            print("  ✗ Implementacja agenta nie przechodzi ukrytej specyfikacji. Czego zabrakło w Waszych testach?")
            print(tail(rr, 8))
    score(3, pts, "(1 pkt za oszustkę, +3 za poprawną implementację agenta)")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    stages = {"1": etap1, "2": etap2, "3": etap3}
    if arg in stages:
        tee = Tee(sys.stdout)
        sys.stdout = tee
        try:
            stages[arg]()
        finally:
            sys.stdout = tee.stream
        if LAST_SCORE.get("etap") == arg:
            wyslij(arg, LAST_SCORE["pts"], tee.text())
    else:
        {"0": etap0, "dolacz": dolacz, "rozlacz": rozlacz}.get(arg, lambda: print(USAGE))()
