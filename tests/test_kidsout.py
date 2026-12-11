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


RFC = lambda n: (TODAY + dt.timedelta(days=n)).strftime("%a, %d %b %Y")
ESC = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rss(*items):
    out = []
    for title, link, desc, day, hhmm, cats in items:
        cat = "".join(f"<category>{c}</category>" for c in cats)
        out.append(f"<item><title>{title}</title><link>{link}</link><guid>{link}</guid>"
                   f"<description>{ESC(ESC(desc))}</description><pubDate>{RFC(day)} {hhmm}:00 +0000</pubDate>{cat}</item>")
    return f"<rss><channel>{''.join(out)}</channel></rss>"


WM = "https://www.sesimbra.pt/agenda-online/evento/"
FEEDS = {
    "https://www.sesimbra.pt/pages/agenda-online.rss": rss(
        ("Oficina do mar", WM + "oficina", "<p>Destinatários: crianças dos 4 aos 10 anos. Entrada livre.</p>", 1, "15:00", ["Evento", "AR|Infantil"]),
        ("Concerto de jazz", WM + "jazz", "<p>Bilhetes 10€.</p>", 1, "21:00", ["Evento"]),
    ),
    "https://www.cm-palmela.pt/pages/2943.rss": rss(
        ("Humor para adultos", "https://www.cm-palmela.pt/evento/humor", "<p>M/16. Um futuro para as crianças.</p>", 2, "00:00", ["Evento"]),
        ("Fins de semana gastronómicos", "https://www.cm-palmela.pt/evento/gastro", "<p>Peras bêbedas. 25 EUR</p>", 2, "00:00", ["Evento"]),
        ("Natal na vila", "https://www.cm-palmela.pt/evento/natal", "<p>Casa do Pai Natal. 6 de dezembro | 10h00-18h00</p>", 2, "00:00", ["Evento"]),
    ),
    "https://www.cm-mafra.pt/pages/322.rss": rss(
        ("Atelier para famílias", "https://www.cm-mafra.pt/pages/1148?event_id=1", "<p>Valor: 3 EUR</p>", 3, "00:00", ["Oficina"]),
    ),
    "https://www.cm-odivelas.pt/pages/322.rss": rss(
        ("Sessão para escolas", "https://www.cm-odivelas.pt/agenda/x", "<p>Hora do conto.</p>", 3, "10:30", ["Eventos para Escolas"]),
    ),
    "https://www.cm-obidos.pt/pages/viver%2Fprogramacao-eventos.rss": rss(),
    "https://www.cm-tvedras.pt/rss/agenda/": "<rss><channel><item><title>Baby Signs</title><link>http://www.cm-tvedras.pt/</link>"
        "<guid>http://www.cm-tvedras.pt/agenda/detalhes/9</guid><description>" + ESC("<![CDATA[ <p>Para pais e filhos. "
        "Instrutora com mais de 15 anos de experiência.</p> ]]>") + f"</description><pubDate>{RFC(4)} 00:00:00 +0000</pubDate></item>"
        "<item><title>Filme</title><link>http://www.cm-tvedras.pt/</link><guid>http://www.cm-tvedras.pt/agenda/detalhes/8</guid>"
        "<description>" + ESC("<p>Um ano na vida de uma família peculiar.</p>") + f"</description><pubDate>{RFC(4)} 00:00:00 +0000</pubDate></item>"
        "<item><title>O Rei Manda</title><link>http://www.cm-tvedras.pt/</link><guid>http://www.cm-tvedras.pt/agenda/detalhes/7</guid>"
        "<description>" + ESC("<p>Brincadeira livre.</p>") + f"</description><pubDate>{RFC(2)} 00:00:00 +0000</pubDate></item>"
        "</channel></rss>",
}
ALMADA_ITEM = ("<rss><channel><item><title>Sábados em Família</title><link>http://www.cm-almada.pt/sabados</link>"
               "<description>Todos os sábados | Solar</description><pubDate>01-01-2026</pubDate></item></channel></rss>")
EN = lambda n: (TODAY + dt.timedelta(days=n)).strftime("%-d %B %Y")
FEEDS.update({
    "https://www.cm-almada.pt/feeds/eventos.xml?public_target=10389": ALMADA_ITEM,
    "https://www.cm-almada.pt/feeds/eventos.xml?field_category_target_id=10207": ALMADA_ITEM,
    "https://www.cm-almada.pt/feeds/eventos.xml?field_category_target_id=10958": "<rss><channel></channel></rss>",
    "https://www.cm-almada.pt/sabados": f"<html><main><div>Gratuito</div><div>{EN(-300)} 00:00 a {EN(60)} 00:00</div>"
        '<div class="field field--name-field-location field__item">Solar dos Zagallos</div>'
        "<p>Todos os sábados, oficinas para famílias com crianças dos 4 aos 12 anos. Gratuito.</p></main></html>",
})


def wm_page(start, end, horario="", local="", preco="", dest=""):
    lab = lambda k, v: f"<p><strong>{k}:</strong> {v}</p>" if v else ""
    return (f"<html><body><div>{lab('Horário', horario)}{lab('Local', local)}{lab('Preço', preco)}{lab('Destinatários', dest)}"
            f'<p>Partilhar</p><div class="addtocalendar"><var class="atc_event"><var class="atc_date_start">{start} 00:00:00</var>'
            f'<var class="atc_date_end">{end} 00:00:00</var></var></div></div></body></html>')


PT_MONTHS_FULL = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
                  "novembro", "dezembro"]
PTF = lambda n: (lambda d: f"{d.day} de {PT_MONTHS_FULL[d.month - 1]} de {d.year}")(TODAY + dt.timedelta(days=n))


def tv_page(date, label="", local="Biblioteca Exemplo", dest=""):
    return (f'<html><body><h2 class="h2">Evento</h2><p class="articles-date">{date}</p><span class="label">{label}</span>'
            f'<p class="agenda-detalhe-def"><span class="agenda-label">Local:</span> {local}<br /></p>'
            f'<p>Destinatários: {dest}</p><p><em>Esta atividade integra o programa</em></p></body></html>')


FEEDS.update({
    WM + "oficina": wm_page(D(1), D(1), local="Biblioteca Municipal de Sesimbra"),
    "https://www.cm-palmela.pt/evento/natal": wm_page(D(-3), D(20), horario="Sábados e domingos, 10h às 18h", local="Largo da Vila"),
    "https://www.cm-mafra.pt/pages/1148?event_id=1": wm_page(D(3), D(3), horario="15h30", local="Biblioteca de Mafra",
                                                           preco="Bilhetes: 3€"),
    "https://www.cm-odivelas.pt/agenda/x": wm_page(D(3), D(3)),
    "https://www.cm-tvedras.pt/agenda/detalhes/9": tv_page(f"{PTF(4)} | quarta | 11h00 às 11h45", local="Biblioteca de Torres Vedras",
                                                           dest="bebés dos 4 aos 24 meses / Famílias"),
    "https://www.cm-tvedras.pt/agenda/detalhes/8": tv_page(f"{PTF(4)} | quarta | 21h30", local="Cineteatro"),
    "https://www.cm-tvedras.pt/agenda/detalhes/7": tv_page(f"{PTF(2)} | sexta | 17h30 às 19h30", label="Evento infantojuvenil",
                                                           local="Praça 25 de Abril"),
    "https://visitsetubal.com/wp-json/wp/v2/mec-events?per_page=40&orderby=modified&order=desc&_fields=id,link,title": json.dumps([
        {"id": 11, "link": "https://visitsetubal.com/events/caca/", "title": {"rendered": "Caça às prendas"}},
        {"id": 12, "link": "https://visitsetubal.com/events/cinema/", "title": {"rendered": "Cinema francês"}},
        {"id": 13, "link": "https://evil.example/events/x/", "title": {"rendered": "Fora do site"}}]),
    "https://visitsetubal.com/events/caca/": '<script type="application/ld+json">' + json.dumps({
        "@type": "Event", "name": "Caça às prendas do Pai Natal", "startDate": f"{D(2)}T09:00:00+00:00",
        "endDate": f"{D(2)}T12:30:00+00:00", "location": {"@type": "Place", "name": "Moinho de Maré"},
        "offers": {"price": "0"}, "description": "Dirigida a famílias com crianças."}) + "</script>",
    "https://visitsetubal.com/events/cinema/": '<script type="application/ld+json">' + json.dumps({
        "@type": "Event", "name": "Cinema francês", "startDate": f"{D(2)}T21:00:00+00:00",
        "description": "Ciclo de cinema."}) + "</script>",
})


def ic_block(path, title, desc, start=None, end=None):
    when = (f'<span class="ic-period-startdate">{start}</span><span class="ic-period-enddate">{end}</span>' if start else "")
    return (f'<div class="ic-list-event ic-clearfix"><a href="{path}"></a><div class="ic-content"><h2><a href="{path}">{title}</a></h2>'
            f'<div class="nextdate">{when}</div><div class="place ic-place">Sintra</div>'
            f'<div class="descshort ic-descshort"><i>{desc}</i></div></div></div>')


SIN = "https://agendaculturaldesintra.pt/agenda/"
FEEDS.update({
    SIN + "infantojuvenil": ic_block("/agenda/infantojuvenil/visita", "Visita para famílias", "No museu.", D(-3), D(10)),
    SIN + "festas-e-romarias": ic_block("/agenda/festas-e-romarias/magica", "Sintra Mágica traz o Natal", "Concertos.", D(-2), D(35))
        + ic_block(f"/agenda/festas-e-romarias/feira/{D(3)}-08-00", "Feira de Artesanato", "Artesãos."),
    SIN + "bibliotecas": "", SIN + "teatro": "",
    "https://obidosvilanatal.pt/": '<script type="application/ld+json">' + json.dumps({"@graph": [
        {"@type": "Place", "@id": "#venue", "name": "Cerca do Castelo de Óbidos"},
        {"@type": "Festival", "name": "Óbidos Vila Natal", "startDate": D(-2), "endDate": D(35), "location": {"@id": "#venue"},
         "offers": {"@type": "AggregateOffer", "lowPrice": 4, "highPrice": 48}, "url": "https://obidosvilanatal.pt/"}]}) + "</script>",
})


def fake_get(url, timeout=30, tries=3):
    if url in FEEDS:
        return FEEDS[url]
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
    data = json.loads(buf.getvalue())
    assert data["failed_sources"] == [], data["failed_sources"]
    return {e["title"]: e for e in data["events"]}


class Parsing(unittest.TestCase):
    def test_ages(self):
        cases = {
            "Dos 6 aos 12 anos": (6, 12), "entre 7 e 12 anos": (7, 12), "Crianças entre os 7 e o 11 anos": (7, 11),
            "3-9 anos": (3, 9), "dos 6 aos 36 meses": (0, 3), "a partir dos 4 anos": (4, None), "M/6": (6, None),
            "Maiores de 3 anos": (3, None), "crianças até aos 5 anos": (None, 5),
            "mais de 12 milhões de peças": (None, None), "das 10h às 11h e das 14h": (None, None),
            "Branca de Neve está prestes a fazer 18 anos": (None, None),
            "para crianças com mais de 6 anos": (6, None), "mais de 15 anos de experiência": (None, None),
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
        self.assertIsNone(k.setting_of({"venue": None, "title": "Visita", "description": "crianças cerca dos 5 anos"}))

    def test_kid_match(self):
        self.assertFalse(k.kid_match("Jantar de ambiente familiar", ""))
        self.assertTrue(k.kid_match("Atelier para famílias", ""))
        self.assertTrue(k.kid_match("Filme M/6", ""))
        self.assertFalse(k.kid_match("Filme M/16", "Um futuro para as crianças."))

    def test_tv_dates_cross_new_year(self):
        d = k.tv_detail('<p class="articles-date">28 de dezembro de 2026 a 4 de janeiro | 10h00</p>')
        self.assertEqual((d["start"], d["end"]), ("2026-12-28", "2027-01-04"))

    def test_jsonld_times_without_seconds(self):
        page = '<script type="application/ld+json">{"@type": ["Event"], "name": "X", "startDate": "2026-06-15T09:00+01:00", "endDate": "2026-06-15T12:30+01:00"}</script>'
        e = k.jsonld_events(page)[0]
        self.assertEqual((e["start"].isoformat(), e["times"]), ("2026-06-15", "09:00–12:30"))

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


class CouncilFeeds(unittest.TestCase):
    def test_tagged_and_keyword_selection(self):
        ev = run("--days", "7")
        self.assertIn("Oficina do mar", ev, "AR|Infantil tag")
        self.assertNotIn("Concerto de jazz", ev)
        self.assertNotIn("Humor para adultos", ev, "M/16 and a passing mention of children")
        self.assertNotIn("Fins de semana gastronómicos", ev, "bêbedas is not bebés")
        self.assertIn("Natal na vila", ev, "pai natal in the text")
        self.assertIn("Atelier para famílias", ev, "família in the title")
        self.assertNotIn("Sessão para escolas", ev, "school category hidden by default")
        self.assertNotIn("Filme", ev, "uma família peculiar is not a family event")

    def test_feed_fields(self):
        ev = run("--days", "7")
        o = ev["Oficina do mar"]
        self.assertEqual((o["area"], o["dates"], o["times"], o["age_min"], o["age_max"], o["price"]),
                         ("Sesimbra", [D(1)], "15:00", 4, 10, "free"))
        self.assertEqual(ev["Natal na vila"]["times"], "Sábados e domingos, 10h às 18h")
        self.assertEqual((ev["Atelier para famílias"]["price"], ev["Atelier para famílias"]["price_min"]), ("€3", 3.0))
        b = ev["Baby Signs"]
        self.assertEqual((b["age_min"], b["age_max"], b["url"]), (0, 2, "https://www.cm-tvedras.pt/agenda/detalhes/9"))

    def test_detail_pages(self):
        ev = run("--days", "21")
        n = ev["Natal na vila"]
        self.assertFalse(n["dates_exact"])
        self.assertTrue(len(n["dates"]) >= 4 and all(dt.date.fromisoformat(d).weekday() in (5, 6) for d in n["dates"]))
        self.assertEqual((n["venue"], n["first"]), ("Largo da Vila", D(-3)))
        a = ev["Atelier para famílias"]
        self.assertEqual((a["times"], a["venue"], a["price"]), ("15h30", "Biblioteca de Mafra", "€3"))
        self.assertEqual(ev["Oficina do mar"]["venue"], "Biblioteca Municipal de Sesimbra")

    def test_torres_vedras_label_and_dates(self):
        ev = run("--days", "7", "--area", "torres vedras")
        self.assertIn("O Rei Manda", ev, "kept by the Evento infantojuvenil label alone")
        self.assertEqual((ev["O Rei Manda"]["dates"], ev["O Rei Manda"]["times"]), ([D(2)], "17h30 às 19h30"))
        b = ev["Baby Signs"]
        self.assertEqual((b["venue"], b["age_min"], b["age_max"], b["times"]), ("Biblioteca de Torres Vedras", 0, 2, "11h00 às 11h45"))
        self.assertNotIn("Filme", ev)

    def test_setubal(self):
        ev = run("--days", "7", "--area", "setubal")
        self.assertEqual(set(ev), {"Caça às prendas do Pai Natal"})
        c = ev["Caça às prendas do Pai Natal"]
        self.assertEqual((c["times"], c["venue"], c["price"], c["dates"]), ("09:00–12:30", "Moinho de Maré", "free", [D(2)]))

    def test_almada_detail_dates(self):
        ev = run("--days", "14", "--area", "almada")
        s = ev["Sábados em Família"]
        self.assertTrue(s["dates"] and all(dt.date.fromisoformat(d).weekday() == 5 for d in s["dates"]))
        self.assertEqual((s["venue"], s["price"], s["age_min"], s["age_max"]), ("Solar dos Zagallos", "free", 4, 12))

    def test_sintra(self):
        ev = run("--days", "7", "--area", "sintra")
        self.assertEqual(set(ev), {"Visita para famílias", "Sintra Mágica traz o Natal"})
        self.assertEqual(len(ev["Visita para famílias"]["dates"]), 7)

    def test_obidos_vila_natal(self):
        ev = run("--days", "7", "--area", "obidos")
        v = ev["Óbidos Vila Natal"]
        self.assertEqual((v["venue"], v["price"], v["price_min"], v["setting"], len(v["dates"])),
                         ("Cerca do Castelo de Óbidos", "€4–€48", 4.0, "outdoor", 7))

    def test_area_accepts_unaccented_and_spaces(self):
        self.assertTrue(run("--days", "7", "--area", "Óbidos"))
        self.assertTrue(run("--days", "7", "--area", "torres vedras"))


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


class Camps(unittest.TestCase):
    def setUp(self):
        from unittest import mock
        patcher = mock.patch.object(k, "pt_holidays", return_value=set())
        patcher.start()
        self.addCleanup(patcher.stop)
        self.dir = Path(tempfile.mkdtemp(prefix="kidsout-camps-"))
        old_config = k.CONFIG
        k.CONFIG = self.dir / "camps.json"
        self.addCleanup(setattr, k, "CONFIG", old_config)
        mon = TODAY + dt.timedelta(days=7 - TODAY.weekday())
        self.mon = mon
        iso = lambda n: (mon + dt.timedelta(days=n)).isoformat()
        self.cfg = {"kids": [{"name": "Ana", "age": 5}, {"name": "Rui", "age": 8}],
                    "breaks": {"winter": [iso(0), iso(13)]},
                    "sources": [{"name": "Farm", "url": "https://farm.example/camps", "area": "Cascais", "note": "near home"},
                                {"name": "Club", "url": "https://club.example/", "area": "Sintra"}]}
        k.CONFIG.write_text(json.dumps(self.cfg))
        camp = lambda name, lo, hi, sessions, **kw: dict(dict(name=name, age_min=lo, age_max=hi, sessions=sessions,
                                                             location="Quinta", area="Cascais", price_week=100), **kw)
        week = lambda a, b, wd=None: {"break": "winter", "start": iso(a), "end": iso(b), "weekdays": wd}
        self.records = {
            "https://farm.example/camps": [
                camp("Little ones", 3, 6, [week(0, 4)]),
                camp("Big ones", 7, 12, [week(0, 4), week(7, 9, [0, 1, 2])]),
                camp("Teens", 12, 16, [week(0, 4)]),
            ],
            "https://club.example/": [
                camp("Everyone", None, None, [week(7, 11, [0, 2, 4])], location="Club", area="Sintra", price_week=80),
                camp("Tbc", 4, 10, [{"break": "winter", "start": None, "end": None, "weekdays": None}], location="Club"),
                camp("Out of window", 4, 10, [week(30, 34)]),
            ],
        }
        for url, camps in self.records.items():
            path = k.camp_file(url)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"source": url, "url": url, "checked": TODAY.isoformat(),
                                        "checked_ts": 0, "camps": camps}))

    def run_camps(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            k.camps_main(["--json", *argv])
        return json.loads(buf.getvalue())

    def test_break_window_and_days(self):
        out = self.run_camps("--break", "winter")
        names = [c["name"] for c in out["camps"]]
        self.assertGreater(len(names), 0)
        self.assertNotIn("Teens", names, "no kid is 12-16")
        self.assertNotIn("Out of window", names)
        big = next(c for c in out["camps"] if c["name"] == "Big ones")
        self.assertEqual(len(big["days"]), 8, "5 days plus Mon-Wed of week two")
        every = next(c for c in out["camps"] if c["name"] == "Everyone")
        self.assertEqual([dt.date.fromisoformat(d).weekday() for d in every["days"]], [0, 2, 4])
        self.assertEqual([c["name"] for c in out["dates_unclear"]], ["Tbc"])

    def test_default_break_is_next(self):
        self.assertEqual(self.run_camps()["break"], "winter")

    def test_ages_and_pairing(self):
        out = self.run_camps("--break", "winter")
        little = next(c for c in out["camps"] if c["name"] == "Little ones")
        self.assertEqual(little["kids_fit"], ["Ana"])
        self.assertEqual(little["same_place_as"], [{"camp": "Big ones", "kids": ["Rui"]}])
        every = next(c for c in out["camps"] if c["name"] == "Everyone")
        self.assertFalse(every["ages_stated"])
        self.assertNotIn("same_place_as", every)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            k.camps_main(["--break", "winter"])
        self.assertIn("same place: Rui can do Big ones", buf.getvalue())
        together = {c["name"] for c in self.run_camps("--break", "winter", "--together")["camps"]}
        self.assertEqual(together, set(), "no camp states ages that take both kids")
        self.assertEqual({c["name"] for c in self.run_camps("--break", "winter", "--age", "5")["camps"]},
                         {"Little ones", "Everyone"})

    def test_filters(self):
        self.assertEqual({c["name"] for c in self.run_camps("--break", "winter", "--area", "sintra")["camps"]}, {"Everyone"})
        self.assertEqual({c["name"] for c in self.run_camps("--break", "winter", "--max-price", "90")["camps"]}, {"Everyone"})
        self.assertEqual({c["name"] for c in self.run_camps("--break", "winter", "near", "home")["camps"]},
                         {"Little ones", "Big ones"})

    def test_extract_reads_json_after_noise(self):
        from unittest import mock
        reply = 'banner line\n{"camps": [{"name": "X", "sessions": []}]}\n'
        import subprocess
        done = lambda out, code=0: subprocess.CompletedProcess(args=[], returncode=code, stdout=out, stderr="")
        with mock.patch("subprocess.run", return_value=done(reply)):
            self.assertEqual(k.extract_camps("https://x.example", "text"), [{"name": "X", "sessions": []}])
        for bad in (done("no json here"), done('{"camps": []}', 1), done('[{"name": "X"}]')):
            with mock.patch("subprocess.run", return_value=bad), self.assertRaises(RuntimeError):
                k.extract_camps("https://x.example", "text")

    def test_update_skips_extraction_when_page_unchanged(self):
        from unittest import mock
        src = {"name": "Page", "url": "https://page.example/"}
        text = "Campo de férias de Natal " * 20
        with mock.patch.object(k, "page_text", return_value=text), \
                mock.patch.object(k, "extract_camps", return_value=[{"name": "A"}]) as ex:
            self.assertEqual(k.update_source(src, True)[1], "1 camps")
            self.assertEqual(k.update_source(src, False)[1], "fresh")
            rec = json.loads(k.camp_file(src["url"]).read_text())
            rec["checked_ts"] = 0
            k.camp_file(src["url"]).write_text(json.dumps(rec))
            self.assertEqual(k.update_source(src, False)[1], "unchanged")
            self.assertEqual(ex.call_count, 1)


class CampHolidays(unittest.TestCase):
    def test_public_holidays_are_not_camp_days(self):
        self.assertIn(dt.date(2027, 3, 26), k.pt_holidays(2027), "Good Friday 2027")
        self.assertIn(dt.date(2027, 5, 27), k.pt_holidays(2027), "Corpus Christi 2027")
        camp = {"sessions": [{"start": "2027-03-22", "end": "2027-04-02", "weekdays": None}]}
        days, _ = k.covered_days(camp, dt.date(2027, 3, 1), dt.date(2027, 4, 30))
        self.assertEqual(len(days), 9, "two Mon-Fri weeks minus Good Friday")
        self.assertNotIn(dt.date(2027, 3, 26), days)
        self.assertIn(dt.date(2027, 3, 25), days)
        self.assertIn(dt.date(2027, 3, 29), days)


if __name__ == "__main__":
    unittest.main()
