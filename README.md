<p align="center"><img src="assets/logo.svg" width="88" alt="Keyntry logo"></p>
<h1 align="center">Keyntry</h1>
<p align="center"><b>Groups keywords and finds content gaps</b></p>
<p align="center">
  <a href="https://github.com/PRATKIG/keyntry/actions/workflows/tests.yml"><img src="https://github.com/PRATKIG/keyntry/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
</p>

**Keyntry is a free, open-source keyword clustering tool.** It turns a keyword list into a content plan: keywords are grouped by topic, split by what the searcher wants, and compared with the pages you already have.

## Quick answers

| Question | Answer |
|---|---|
| **What is Keyntry?** | A free command-line tool that groups keywords and finds content gaps |
| **Who is it for?** | SEO specialists, content planners and founders with a keyword export and no plan yet |
| **What do I give it?** | A CSV of keywords with search volumes |
| **What do I get?** | Topics, the pages each topic needs, and the pages you are missing |
| **What does it need?** | Python 3.10 or newer, nothing else |
| **Does it cost anything?** | No. It is open source under the MIT license, with no API key or account |

**Jump to:** [Why it exists](#why-it-exists) · [Install](#install) · [Examples](#examples) · [How it works](#how-it-works) · [Limits](#limits) · [FAQ](#faq)

## Why it exists

A keyword tool gives you hundreds of phrases. Many of them mean the same thing, some need completely different pages, and nothing tells you which is which. Sorting them by hand takes hours.

Keyntry does the sorting. It puts phrases about the same thing together, then separates people who want to learn from people who want to buy, because one page rarely serves both. Give it a list of your pages and it also shows what you have not written yet.

## Install

```bash
pip install git+https://github.com/PRATKIG/keyntry
```

It needs Python 3.10 or newer and nothing else.

## Try it

```bash
keyntry keywords.csv
keyntry keywords.csv --pages pages.csv      # compare with pages you already have
keyntry keywords.csv --json
```

`keywords.csv` needs `keyword` and `volume`. `difficulty` and `urls` are optional. `pages.csv` needs `url` and `title`.

## Examples

### See a full report

The volumes in `examples/` are made up.

```text
$ keyntry examples/keywords.csv --pages examples/pages.csv

23 keywords -> 4 topics -> 11 pages

espresso machine  (124,000/month)
  informational  95,800  -> no page yet
    espresso machine, descaling espresso machine, how to descale espresso machine
  commercial     25,800  -> no page yet
    best espresso machine 2026, espresso machine reviews
  transactional   2,400  -> no page yet
    espresso machine repair near me
coffee grinder  (90,200/month)
  informational  58,900  -> no page yet
    coffee grinder, burr coffee grinder, how to clean a coffee grinder, cleaning coffee grinder
  commercial     27,100  -> /reviews/grinders
    best coffee grinder
  transactional   4,200  -> no page yet
    coffee grinder price, coffee grinders for sale
french press  (81,520/month)
  informational  70,900  -> /guides/french-press
    french press, how to use a french press, french press ratio
  commercial      9,900  -> no page yet
    best french press
  transactional     720  -> no page yet
    buy french press
cold brew coffee  (73,100/month)
  informational  67,700  -> /guides/cold-brew
    cold brew coffee, how to make cold brew coffee, cold brew ratio, cold brew coffee ratio
  commercial      5,400  -> no page yet
    best cold brew maker

Write next
  1. coffee grinder (informational, 58,900/month)
  2. espresso machine (informational, 95,800/month)
  3. best espresso machine 2026 (commercial, 25,800/month)
  4. best french press (commercial, 9,900/month)
  5. best cold brew maker (commercial, 5,400/month)
```

### Group phrases that share no words

"Budget flights" and "low cost airfare" mean the same thing. If your file includes the top search results for each keyword, Keyntry can tell:

```text
$ cat examples/with-results.csv

keyword,volume,urls
budget flights,90000,a.example|b.example|c.example|d.example
low cost airfare,12000,a.example|b.example|c.example|e.example
flight tracker,60000,x.example|y.example|z.example
```

```text
$ keyntry examples/with-results.csv

3 keywords -> 2 topics -> 2 pages

budget flights  (102,000/month)
  informational 102,000
    budget flights, low cost airfare
flight tracker  (60,000/month)
  informational  60,000
    flight tracker
```

## How it works

1. **Separate topic from intent.** "best", "buy" and "how to" say what the searcher wants, not what they are asking about, so they are set aside before grouping.
2. **Group by topic.** Keywords are compared by cosine similarity, with rare words weighted higher. The busiest keywords go first and become the topic names.
3. **Use search results when you have them.** Fill the `urls` column with the top results, separated by `|`, and keywords sharing three or more are grouped whatever their wording. That is how "cheap flights" and "low cost airfare" end up together.
4. **Split by intent.** Someone comparing grinders and someone cleaning one need different pages.
5. **Find gaps.** A page covers a group only if its title matches both topic and intent. The rest are ranked by volume, discounted by difficulty.

## Limits

- Without `urls`, grouping goes by wording, so synonyms stay apart.
- Intent rules and word lists are English only.
- Bare terms such as "coffee grinder" have no intent word and are filed as informational. Check the results page for those.
- Page matching reads titles, not page content.

## FAQ

### How do I group keywords by topic?

Run `keyntry keywords.csv`. The file needs a `keyword` and a `volume` column.

### What is search intent?

What the searcher wants to do. Keyntry uses four types: informational (learn), commercial (compare), transactional (buy) and navigational (reach a site).

### How do I find content gaps?

Add `--pages pages.csv` with the URL and title of your pages. Keyntry marks each topic and intent that no page covers and ranks them by opportunity.

### What is keyword clustering?

Grouping keywords that one page can answer, so you write one strong page instead of several weak ones.

### Where do I get keywords and volumes?

From any keyword tool that exports a CSV. Rename the columns to `keyword` and `volume`.

### How many pages should one topic have?

Usually one for each intent. A guide, a comparison and a product page can all cover the same topic without competing.

### My groups are too big or too small. What can I change?

Raise `--threshold` for smaller groups or lower it for bigger ones. The default is 0.5.

### How is opportunity calculated?

Search volume reduced by difficulty. 1,000 searches at difficulty 80 count as 200. If difficulty is unknown, it is taken as 50.

## More free tools

- [Serpweft](https://github.com/PRATKIG/serpweft) finds missed clicks in Search Console
- [Citequill](https://github.com/PRATKIG/citequill) checks articles against their sources
- [Luminaudit](https://github.com/PRATKIG/luminaudit) crawls a site for technical SEO problems

Found a bug or missing something? [Open an issue](https://github.com/PRATKIG/keyntry/issues).

## Development

```bash
git clone https://github.com/PRATKIG/keyntry && cd keyntry
pip install -e .
python -m unittest discover -s tests
```

## License

MIT

## About the author

Hi, I'm Prateek. I founded [SettleBuddy](https://settlebuddy.io), one AI app for your whole move to a new country. It covers visas, housing, learning the language and settling in.

Made by **Prateek Singh** ([Instagram](https://www.instagram.com/yours_trulyprateek/)), founder of **SettleBuddy** ([settlebuddy.io](https://settlebuddy.io))
