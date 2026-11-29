import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ["KIDSOUT_CACHE"] = tempfile.mkdtemp(prefix="kidsout-test-")
k = SourceFileLoader("kidsout", str(ROOT / "kidsout")).load_module()

TODAY = dt.date.today()
D = lambda n: (TODAY + dt.timedelta(days=n)).isoformat()
PT_MON = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
PT = lambda n: (lambda d: f"{d.day:02d} {PT_MON[d.month - 1]} {d.year}")(TODAY + dt.timedelta(days=n))


def alx_event(id, title, desc, audience=(), dates=(0,), price_cat="unknown", price_val="", venue="Teatro Exemplo"):
    names = {"criancas": "crianças", "familias": "famílias", "escolas": "escolas", "bebes": "bebés"}
    return {
        "id": id, "title": {"rendered": title}, "subtitle": "", "subject": "teatro",
        "string_dates": "", "string_times": "sáb: 11h", "description": [desc],
        "venue": {"v": {"name": venue}}, "tags_name_list": [],
        "target_audience": {a: {"name": names.get(a, a)} for a in audience} or [],
        "link": f"https://www.agendalx.pt/events/event/e{id}/",
        "occurences": [D(n) for n in dates], "StartDate": D(min(dates)), "LastDate": D(max(dates)),
        "price_cat": price_cat, "price_val": price_val, "featured_media_large": None,
    }


ALX = [
    alx_event(1, "Teatro para pequenos", "Uma peça divertida. 3-9 anos", ["criancas", "familias"],
              price_cat="value", price_val='a:1:{i:0;a:2:{s:5:"value";s:1:"8";s:11:"description";s:8:"criança";}}'),
    alx_event(2, "Conferência sobre arquitetura", "Debate para adultos.", []),
    alx_event(3, "Sessão escolar", "Visita orientada.", ["escolas"]),
    alx_event(4, "Exposição de peças", "Mais de 12 milhões de peças para toda a família.", ["familias"],
              venue="Parque Exemplo", price_cat="free"),
    alx_event(5, "Concerto juvenil", "Música.", ["+6"]),
    alx_event(8, "Peça para adolescentes", "Drama.", ["+16"]),
    alx_event(6, "Hora do conto para bebés", "Histórias.", ["bebes"], price_cat="free", venue="Biblioteca Exemplo"),
    alx_event(7, "Teatro antigo", "Já passou.", ["criancas"], dates=(-10, -5)),
]
ALX_PAGES = {e["link"]: f"<html><article><p>{e['description'][0]}</p></article></html>" for e in ALX}

LISTING = "".join(f'<a href="/pt/agenda/ev-{i}?id={i}">x</a>' for i in (101, 102, 103, 104))


def cas_page(title, data, horario="", local="Museu Exemplo", freguesia="Cascais e Estoril", preco="Gratuito", desc=""):
    h = f'<div class="field--label">Horário</div><div>[ ver detalhe ] {horario}</div>' if horario else ""
    return (f"<html><head><title>{title} | Cascais 360º</title></head><body>"
            f'<div class="evento full"><div class="field--label">Data</div><div>{data}</div>{h}'
            f'<div class="field--label">Local</div><div>[ + info ] <span>Nome</span> {local} <span>Morada</span> Rua 1 '
            f"<span>Freguesia</span> {freguesia} <span>Geolocalização</span> 38.7,-9.4</div>"
            f'<div class="field--label">Preço</div><div>{preco}</div>'
            f'<div class="field--label">Descrição</div><div><p>{desc}</p> info@example.com</div>'
            f'<div class="field--label">Mais Info</div></div></body></html>')


CAS = {
    "https://360.cascais.pt/pt/agenda/infantil": LISTING,
    "https://360.cascais.pt/pt/agenda/ev-101?id=101": cas_page(
        "Workshop no museu", f"{PT(0)} | 10h30 - 12h15", preco="Participação gratuita, mediante inscrição.",
        desc="Público-alvo: famílias com crianças dos 6 aos 12 anos"),
    "https://360.cascais.pt/pt/agenda/ev-102?id=102": cas_page(
        "Oficina de borboletas", f"{PT(-30)} a {PT(30)}", horario="3ª a domingo (10h às 13h)",
        local="Borboletário Exemplo", preco="5€/participante comprar",
        desc="Destinam-se a grupos superiores a 15 pessoas. Crianças entre os 7 e o 11 anos"),
    "https://360.cascais.pt/pt/agenda/ev-103?id=103": cas_page(
        "Missão Natal", f"{PT(0)} | 15h30", desc="EVENTO ESGOTADO Uma aventura de Natal."),
    "https://360.cascais.pt/pt/agenda/ev-104?id=104": cas_page(
        "Feira no jardim", f"{PT(-5)} a {PT(60)}", horario="Domingos das 10h às 17h",
        local="Jardim Exemplo", preco="Entrada livre", desc="Insufláveis e pinturas faciais."),
}


def fake_get(url, timeout=30, tries=3):
    if url.startswith("https://www.agendalx.pt/wp-json/agendalx/v1/events"):
        page = int(url.rsplit("page=", 1)[1])
        return json.dumps(ALX if page == 1 else [])
    if url in ALX_PAGES:
        return ALX_PAGES[url]
    if url in CAS:
        return CAS[url]
    raise AssertionError(f"unexpected network call: {url}")


def run(*args, wet=False):
    def fake_forecast(areas, refresh):
        day = {"summary": "rain" if wet else "clear", "rain_prob": 90 if wet else 0, "rain_mm": 9.0 if wet else 0.0,
               "temp_max": 15.0}
        return {a: {D(n): day for n in range(-1, 70)} for a in areas}

    orig_get, orig_fc = k.get, k.forecast
    k.get, k.forecast = fake_get, fake_forecast
    for f in Path(os.environ["KIDSOUT_CACHE"]).rglob("*.json"):
        f.unlink()
    sys.argv = ["kidsout", "--json", *args]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            k.main()
    finally:
        k.get, k.forecast = orig_get, orig_fc
    return {e["title"]: e for e in json.loads(buf.getvalue())["events"]}


class Parsing(unittest.TestCase):
    def test_ages(self):
        cases = {
            "Dos 6 aos 12 anos": (6, 12), "entre 7 e 12 anos": (7, 12), "Crianças entre os 7 e o 11 anos": (7, 11),
            "3-9 anos": (3, 9), "dos 6 aos 36 meses": (0, 3), "a partir dos 4 anos": (4, None), "M/6": (6, None),
            "Maiores de 3 anos": (3, None), "crianças até aos 5 anos": (None, 5),
            "mais de 12 milhões de peças": (None, None), "das 10h às 11h e das 14h": (None, None),
            "Branca de Neve está prestes a fazer 18 anos": (None, None),
        }
        for text, want in cases.items():
            self.assertEqual(k.ages_from(text), want, text)

    def test_weekdays(self):
        cases = {
            "De 3ª a 6ª feira": {1, 2, 3, 4}, "4ª a domingo": {2, 3, 4, 5, 6}, "Sábados e domingos": {5, 6},
            "fins de semana": {5, 6}, "Terça a sexta": {1, 2, 3, 4}, "Domingos das 10h": {6}, "10h00 - 12h00": set(),
        }
        for text, want in cases.items():
            self.assertEqual(k.weekdays_from(text), want, text)

    def test_prices(self):
        cases = {
            "free": (0.0, 0.0), "€8": (8.0, 8.0), "€8–€10": (8.0, 10.0), "5,00 € / participante": (5.0, 5.0),
            "Inscrição: 15€ (seguro incluído)": (15.0, 15.0), "sessão às 10h, 3 anos": (None, None), None: (None, None),
        }
        for text, want in cases.items():
            self.assertEqual(k.price_range(text), want, text)

    def test_alx_serialized_price(self):
        e = {"price_cat": "value", "price_val": 'a:2:{i:0;a:1:{s:5:"value";s:10:"20€ a 25";}i:1;a:1:{s:5:"value";s:4:"7,50";}}'}
        self.assertEqual(k.alx_price(e), ("€7.5–€25", None))
        self.assertEqual(k.alx_price({"price_cat": "free"}), ("free", None))

    def test_setting(self):
        self.assertEqual(k.setting_of({"venue": "Museu do Mar"}), "indoor")
        self.assertEqual(k.setting_of({"venue": "Jardim dos Passarinhos"}), "outdoor")
        self.assertEqual(k.setting_of({"venue": "Mercado da Vila", "title": "Domingos", "description": "Insufláveis"}), None)
        self.assertEqual(k.setting_of({"venue": "Quinta X", "title": "Concerto"}), "outdoor")

    def test_safe_strips_terminal_escapes(self):
        self.assertNotIn("\x1b", k.safe("ok\x1b]0;title\x07\x1b[31m"))


class Sources(unittest.TestCase):
    def test_agenda_lx_selection(self):
        ev = run("--days", "7")
        self.assertIn("Teatro para pequenos", ev)
        self.assertNotIn("Conferência sobre arquitetura", ev)
        self.assertNotIn("Sessão escolar", ev, "school-only sessions hidden by default")
        self.assertNotIn("Teatro antigo", ev, "past events dropped")
        t = ev["Teatro para pequenos"]
        self.assertEqual((t["age_min"], t["age_max"], t["price"], t["price_min"]), (3, 9, "€8", 8.0))
        self.assertEqual(ev["Concerto juvenil"]["age_min"], 6)
        self.assertNotIn("Peça para adolescentes", ev, "+16 only is not a kids' event")
        self.assertEqual((ev["Hora do conto para bebés"]["age_min"], ev["Hora do conto para bebés"]["age_max"]), (0, 3))
        self.assertEqual((ev["Exposição de peças"]["age_min"], ev["Exposição de peças"]["age_max"]), (None, None))

    def test_cascais_parse(self):
        ev = run("--days", "7", "--area", "cascais", "--schools", "--sold-out")
        self.assertEqual(len(ev), 4)
        w = ev["Workshop no museu"]
        self.assertEqual((w["age_min"], w["age_max"], w["price"], w["times"], w["dates"]), (6, 12, "free", "10h30 - 12h15", [D(0)]))
        self.assertTrue(ev["Oficina de borboletas"]["groups_only"])
        self.assertEqual((ev["Oficina de borboletas"]["age_min"], ev["Oficina de borboletas"]["price_min"]), (7, 5.0))
        self.assertTrue(ev["Missão Natal"]["sold_out"])
        f = ev["Feira no jardim"]
        self.assertFalse(f["dates_exact"])
        self.assertTrue(all(dt.date.fromisoformat(d).weekday() == 6 for d in f["dates"]))
        self.assertEqual((f["price"], f["setting"], f["locality"]), ("free", "outdoor", "Cascais e Estoril"))

    def test_cascais_defaults_hide_groups_and_sold_out(self):
        ev = run("--days", "7", "--area", "cascais")
        self.assertNotIn("Oficina de borboletas", ev)
        self.assertNotIn("Missão Natal", ev)


class Filters(unittest.TestCase):
    def test_age(self):
        ev = run("--days", "7", "--age", "5")
        self.assertIn("Teatro para pequenos", ev)
        self.assertIn("Concerto juvenil", run("--days", "7", "--age", "7"))
        self.assertNotIn("Concerto juvenil", ev)
        self.assertNotIn("Hora do conto para bebés", ev)
        self.assertIn("Exposição de peças", ev, "unknown age passes")
        self.assertNotIn("Exposição de peças", run("--days", "7", "--age", "5", "--strict-age"))

    def test_price(self):
        ev = run("--days", "7", "--max-price", "5")
        self.assertNotIn("Teatro para pequenos", ev)
        self.assertIn("Exposição de peças", ev)
        self.assertIn("Concerto juvenil", ev, "unknown price passes")
        self.assertNotIn("Concerto juvenil", run("--days", "7", "--max-price", "5", "--strict-price"))
        self.assertTrue(all(e["price"] == "free" for e in run("--days", "7", "--free").values()))

    def test_weather(self):
        self.assertIn("Feira no jardim", run("--days", "7", "--skip-rain"))
        wet = run("--days", "7", "--skip-rain", wet=True)
        self.assertNotIn("Feira no jardim", wet)
        self.assertNotIn("Exposição de peças", wet, "venue 'Parque' is outdoor")
        self.assertIn("Workshop no museu", wet)
        self.assertEqual(run("--days", "7", "--forecast")["Workshop no museu"]["weather"][D(0)]["summary"], "clear")

    def test_indoor_outdoor(self):
        self.assertTrue(all(e["setting"] != "outdoor" for e in run("--days", "7", "--indoor").values()))
        self.assertTrue(all(e["setting"] != "indoor" for e in run("--days", "7", "--outdoor").values()))

    def test_search_and_window(self):
        self.assertEqual(set(run("--days", "7", "borboletas", "--schools")), {"Oficina de borboletas"})
        self.assertTrue(run("--today"))


if __name__ == "__main__":
    unittest.main()
