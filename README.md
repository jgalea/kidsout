<div align="center">

# kidsout

[![License](https://img.shields.io/badge/LICENSE-MIT-5C9E31?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/PYTHON-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Built by](https://img.shields.io/badge/BUILT%20BY-JGALEA-8A2BE2?style=for-the-badge&logo=github&logoColor=white)](https://github.com/jgalea)

**What's on for kids around Lisbon, from Óbidos to Setúbal, from the terminal or your AI agent.**

</div>

Pulls the public council agendas for Lisbon, Cascais, Sintra, Mafra and Ericeira, Odivelas, Almada, Palmela, Sesimbra, Setúbal, Torres Vedras and Óbidos, keeps what's meant for children and families, and filters by date, age, area and price. Shows, story hours, museum workshops, Christmas markets and exhibitions, each with its venue, times, ages, price and a link to book.

Python 3.9+ standard library only. No account or API key.

## Install

```
mkdir -p ~/.local/bin
curl -fsSL https://raw.githubusercontent.com/jgalea/kidsout/main/kidsout -o ~/.local/bin/kidsout
chmod +x ~/.local/bin/kidsout
```

If `kidsout` isn't found afterwards, add `~/.local/bin` to your PATH: `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc` and open a new terminal.

## Usage

```
kidsout                          the next 14 days
kidsout --weekend --age 5,7      this weekend, for a 5 and a 7 year old
kidsout --today --area cascais   today in Cascais
kidsout --days 30 --area obidos  Óbidos this month
kidsout --days 30 --free natal   free Christmas events in the next month
kidsout --weekend --max-price 10 under €10 this weekend
kidsout --weekend --skip-rain    this weekend, outdoor plans only on dry days
kidsout --from 2026-12-19 --to 2026-12-24 --no-ongoing
```

| Option | What it does |
|---|---|
| `--today`, `--weekend`, `--days N` | the window (default 14 days); `--from` and `--to` take dates |
| `--age N` | your children's ages, repeated or comma-separated; keeps events that suit at least one |
| `--strict-age` | drop events that don't state an age |
| `--area NAME` | one area, repeatable: `lisboa`, `cascais`, `sintra`, `mafra`, `odivelas`, `almada`, `palmela`, `sesimbra`, `setubal`, `"torres vedras"`, `obidos` |
| `--free` | free events only |
| `--max-price EUR` | cheapest listed ticket at or under this many euros |
| `--strict-price` | drop events that don't state a price |
| `--indoor`, `--outdoor` | drop events known to be the other kind |
| `--forecast` | add the daily forecast for each event's area |
| `--skip-rain` | drop outdoor events on days with rain forecast |
| `--no-ongoing` | hide exhibitions and shows that run for over a month |
| `--schools` | include sessions only for school or organised groups |
| `--sold-out` | include events marked sold out |
| `--json` | structured output |
| `--refresh` | fetch again instead of using the cache |
| `--sources` | list the sources |

Words after the options search titles, descriptions and venues, accent-insensitive.

```
$ kidsout --today --age 7
  Sun 29 Nov     A Fábrica da Eletricidade para os mais pequenos
                 Lisboa · MAAT - Museu de Arte, Arquitetura e Tecnologia · ages 7–12 · €8
                 sáb: 10h30; dom: 10h30
                 https://www.agendalx.pt/events/event/a-fabrica-da-eletricidade-para-os-mais-pequenos/
```

## Holiday camps

`kidsout camps` answers "who can take the kids during the school break". You list the camp pages you care about, `--update` reads each one and has Claude pull out the sessions, ages, prices, hours and how to book, and the search runs offline against what it found.

```
kidsout camps                     the next school break, for the kids in your config
kidsout camps --break easter      a named break
kidsout camps --together          only camps that take all the kids
kidsout camps --area cascais --max-price 150
kidsout camps --from 2027-07-05 --to 2027-07-16 --age 6
kidsout camps --update            read the camp pages again (each is re-read monthly)
kidsout camps --status            when each page was read, and any errors
```

Camps that take all the kids come first, then camps where siblings in different age groups can go to the same place. Each camp shows the days it runs within the break, its price, hours, lunch, a link to book and when its page was last read.

The config lives at `~/.config/kidsout/camps.json` (or `KIDSOUT_CONFIG`):

```json
{
  "kids": [{"name": "Ana", "born": "2020-05-14"}, {"name": "Rui", "age": 8}],
  "breaks": {"christmas": ["2026-12-14", "2027-01-03"], "easter": ["2027-03-29", "2027-04-09"]},
  "sources": [
    {"name": "Example Surf School", "url": "https://example.com/campos-de-ferias", "area": "Cascais", "note": "English-speaking"}
  ]
}
```

`--update` needs the [Claude Code](https://claude.com/product/claude-code) CLI (`claude`) on your PATH, and `pdftotext` (from poppler) for camp programmes published as PDFs.

## Sources

| Key | Area | Source |
|---|---|---|
| `agendalx` | Lisboa | [Agenda LX](https://www.agendalx.pt), the city's culture agenda |
| `cascais360` | Cascais | [Cascais 360](https://360.cascais.pt/pt/agenda/infantil), the council agenda's kids section |
| `sintra` | Sintra | [Agenda Cultural de Sintra](https://agendaculturaldesintra.pt/agenda/infantojuvenil): kids, festivals, libraries and theatre |
| `mafra` | Mafra | [Mafra council agenda](https://www.cm-mafra.pt/pages/1), Ericeira included |
| `odivelas` | Odivelas | [Odivelas council agenda](https://www.cm-odivelas.pt/descubra-odivelas/agenda-e-eventos/agenda-municipal) |
| `almada` | Almada | [Almada council agenda](https://www.cm-almada.pt/eventos), families and children |
| `palmela` | Palmela | [Palmela council agenda](https://www.cm-palmela.pt/viver/cultura/agenda-de-eventos) |
| `sesimbra` | Sesimbra | [Sesimbra council agenda](https://www.sesimbra.pt/agenda-online) |
| `setubal` | Setúbal | [Visit Setúbal](https://visitsetubal.com/eventos/), the council's tourism agenda |
| `torresvedras` | Torres Vedras | [Torres Vedras council agenda](https://www.cm-tvedras.pt/agenda/) |
| `obidos` | Óbidos | [Óbidos council agenda](https://www.cm-obidos.pt/viver/programacao-eventos) |
| `obidosvilanatal` | Óbidos | [Óbidos Vila Natal](https://obidosvilanatal.pt), the Christmas village in the castle |

Council agendas that tag children's events are filtered on the tag; the rest on the title and on clear phrases in the description, such as an age range or "para toda a família". Each event's own page supplies its full date range, times, venue, price and stated ages.

Listings are cached for 6 hours and event pages for 24 in `~/.cache/kidsout` (`KIDSOUT_CACHE` to move it), so repeat questions answer in under a second. Event text stays in Portuguese, as published.

## From an AI agent

`--json` is built for agents. Give the agent the children's ages and interests, let it run `kidsout --json` with the matching filters, and have it pick and explain what fits. Ages, prices and dates come straight from the listing text; a field the listing doesn't state is `null`.

```
{"from": "2026-11-29", "to": "2026-11-29", "ages": [7], "count": 33, "failed_sources": [], "events": [{
  "id": "agendalx-206049", "source": "agendalx", "area": "Lisboa", "locality": null,
  "title": "A Fábrica da Eletricidade para os mais pequenos", "subtitle": null, "category": "visitas guiadas",
  "audience": ["criancas"], "schools_only": false, "groups_only": false, "sold_out": false, "age_min": 7, "age_max": 12,
  "dates": ["2026-11-29"], "dates_exact": true, "first": "2026-11-29", "last": "2026-12-27", "ongoing": false,
  "times": "sáb: 10h30; dom: 10h30", "when": "1 agosto a 27 dezembro 2026",
  "venue": "MAAT - Museu de Arte, Arquitetura e Tecnologia", "price": "€8", "price_min": 8.0, "price_max": 8.0, "price_note": "criança",
  "description": "Para que serve a eletricidade? ...", "url": "https://www.agendalx.pt/events/...", "image": "https://...",
  "lang": "pt"}]}
```

`dates` are the days the event runs inside the window. When `dates_exact` is `false` they're worked out from the opening days in the listing, so the event page has the final word. `price` is `"free"`, a euro amount or range, or the listing's own wording; `price_min` and `price_max` are the same in euros (`0` when free, `null` when the listing gives none). `setting` is `"indoor"`, `"outdoor"` or `null`, read from the venue and description. With `--forecast` each event gets `weather`, keyed by date, with `summary`, `rain_prob`, `rain_mm` and `temp_max` from [Open-Meteo](https://open-meteo.com), up to 16 days ahead. `--skip-rain` counts a day as wet at a 50% chance of rain or 1 mm forecast. `failed_sources` names any source that couldn't be reached on this run.

## Tests

```
python3 -m unittest discover -s tests
```

The tests run against small sample pages shaped like each source's markup, with the network switched off.

Unofficial and read-only, and not connected to any of the councils or venues.
