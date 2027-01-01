---
name: my-year-in-movies
description: Build a shareable, swipeable year in review of someone's movies from whatever they have, such as Letterboxd, IMDb or Trakt exports, streaming history, a spreadsheet, a list typed from memory, or theater tickets (apps, Wallet passes, emails, screenshots, recordings). Works for one person, a couple, a family or a movie club, at home or in theaters. Use whenever someone wants a movie wrapped, a cinema or Letterboxd year in review, a recap of films they watched or tickets they bought, a family movie night recap, or wants theater tickets checked against their film diary, even if they never say "Wrapped".
---

# My Year in Movies

Turn a year of movie-watching into a swipeable set of cards. The hard part isn't the page. It's getting numbers the person recognizes as true: tickets contain rebookings and skipped shows, diaries contain unfinished films, and a second account can hide a month of trips. So the order is collect, reconcile, ask, then build.

Everyone's movie year is different. Someone with 12 family movie nights and no ratings deserves as good a result as someone with 300 logged films, so let the person's own habits decide the cards, look and tone.

`SKILL_DIR` below is this skill's folder. Keep working files outside it.

## 1. Collect

Any one of these is enough to start. Begin with what's there and add the rest as it arrives. Never ask for an app they don't use.

- **Letterboxd export:** on the website, Settings > Data > Export your data. It's a zip. Pass it as it is.
- **IMDb, Trakt, streaming history, spreadsheets:** pass any CSV with a title column to `--diary` (repeat it for several files). IMDb ratings are out of 10, so add `--scale 10`, and its dates are when a film was rated, not watched, so ask if that matters. Streaming history often writes 1/4/26: ask which comes first and add `--dates mdy` or `dmy`. These lists mix in TV, trailers and half-watched films, so remove what the person doesn't want counted.
- **Memory:** type the list into a CSV with `title` and whatever else they know. Dates can be exact, a month (`2026-07`) or blank. Useful prompts: trips, holidays, bad weather weeks, who they watched with, what they told friends to see.
- **Apple Wallet or Google Wallet:** expired passes are the best cure for a gap. They survive old accounts and show format, seat and ticket count. A pass can show the booking before a change, so when it disagrees with the app or diary, trust the later one or ask.
- **Theater history:** a screen recording of slowly scrolling through past tickets works best, and screenshots or order emails work too. Ask whether they have more than one account or chain, and about studio or ticketing apps. These are the usual reason trips are missing.
- **Photos and keepsakes:** always ask, once, since people rarely think to offer them. Lobby selfies, dinner before the movie, ticket stubs, popcorn buckets, posters, the sofa, the pet that watched along. Ask early, and again when the first version is ready if none came. A year without photos still works.

Read recordings as images:

```bash
SKILL_DIR/scripts/sheets.sh recording.mp4 work/amc 2
```

Look at every sheet. If a title or date jumps between frames, rerun at 4 to 6 frames per second. Check where the history starts, since many apps only show recent months. Skip upcoming showings.

Write every ticket, duplicates included, to `work/tickets.csv`:

```
date,time,title,theater,format,seats,seat,source
2026-05-14,7:00pm,Example Film,AMC Example 12,Dolby,2,H-7,AMC app
```

`seats` is how many tickets and `seat` is the first one. Leave blank what the app doesn't show. Don't guess it. macOS screenshot names contain a special space before AM or PM, so use a wildcard if a path isn't found.

## 2. Reconcile

```bash
python3 -I SKILL_DIR/scripts/wrapped.py --year 2026 --letterboxd export.zip --tickets work/tickets.csv --out work
```

Use `--letterboxd`, `--diary` and `--tickets` in any combination. This writes `work/issues.md` (what to ask) and `work/stats.json` (every number for the cards).

Any extra column in a `--diary` file (genre, director, country, `with`, `where`) is counted under `groups` in `stats.json`, with watches, titles and average rating. Separate several values with `;`. For Letterboxd, which has no genres, write `work/tags.csv` with `title,year,genre,director,runtime` and pass `--tags`. Tag only what you're sure of, and say on the card that the tags are yours. `runtime` in minutes gives total hours and how many films had none.

## 3. Ask before counting

Go through `issues.md` with the person. Ask the few questions that change totals first, four at most at a time, and group similar ones:

- Same film and showtime twice: a rebooking, or tickets for other people?
- A ticket that was never logged: skipped, or forgot to log it?
- Logged without a rating: finished, or gave up?
- A new release or a review that mentions a theater, with no ticket: another account?

Record the answers in `work/decisions.json`, then rerun with `--decisions work/decisions.json`:

```json
{"drop_tickets": [{"date": "2026-10-24", "title": "Example Film"}],
 "drop_watches": [{"date": "2026-11-02", "title": "Unfinished Film"}],
 "add_watches": [{"date": "2026-10-06", "title": "Forgot To Log", "year": 1996, "rating": 3, "rewatch": false}],
 "not_rewatches": [{"date": "2026-12-08", "title": "Finished On Second Try"}],
 "aliases": {"Theater App Title": "Diary Title"},
 "reviewed": [{"date": "2026-01-23", "title": "Unrated But Finished"}]}
```

`reviewed` keeps an entry and stops asking about it. For a trip they remember without a ticket, add a row to `tickets.csv` with what they know. If an unfinished first try is dropped, the later full watch is usually marked as a rewatch in the diary, so add it to `not_rewatches`.

Keep edits in these files, never in the totals. Every later correction then flows through to every card.

## 4. Choose the story

First find out who this is for. Most of it shows in the data; ask only what doesn't, such as what they loved this year, who will see it, and whether they want it funny, warm or nerdy.

| They are mostly | Lead with | Skip |
|---|---|---|
| a diary keeper with ratings and reviews | hot takes, changed ratings, standouts in genres they rate low | explaining the basics |
| a theater regular | theaters, showtimes, formats, streaks, ticket stubs | home viewing guilt |
| a home or streaming watcher (cover `"scene": "home"`) | comfort rewatches, marathons, late nights, who was on the sofa | theater cards |
| a family, couple or club | who picked what, the repeat request, the one everyone agreed on, photos; write "we" | solo averages, unless they enjoy arguing about them |
| a casual watcher, under about 25 films | every film by name (`credits`), the best, the surprise, one story per season | histograms, percentages, comparisons with heavy viewers |
| a genre or director fan | the deep dive, a ranking, a matching theme | a thin spread of other genres |

Then choose cards from `references/cards.md`. Read their reviews too: short lines in their own words are what people enjoy most. Copy quotes exactly, with the film named. With no reviews, ask for a one-line verdict on three or four films.

- Use as many cards as the year supports: 6 to 9 for a small year, 12 to 17 for most, more only if the person keeps asking.
- Look for the odd, specific finding ("every group trip was a film print") over the generic total. A small number can be the best one.
- Read every review, list title and list description before choosing cards, and look for a story the person was already telling: a running joke, a season they named, a grudge, a person they kept coming back to. It often beats any statistic.
- Celebrate the year they had. Don't rank people by volume, and don't make fewer films sound like a failure.
- Pick a palette and themes that fit their taste, not the default. Write the whole page in their language, with `lang` and `labels`.
- Draw small tiles for favorite films from details they bring up. What a film means to them beats its plot, so ask what the joke or moment is.
- **Always end on a share card** (`summary`), made to be screenshotted and sent to friends. It has to work for someone who sees nothing else: whose year it is, two to four numbers, and two to five lines with the most personal picks. Here, funny or personal titles such as "season of the year", "review of the year" and "lowest point" beat plain totals. It must fit one phone screen. Tapping it hides the buttons for a clean picture. `build.py` adds a plain one if you forget, but write your own. Strangers may see it, so ask before it names their regular theater, home town or anyone else.
- Take every number from `stats.json` or compute it in code. Hedge where the data is partial: showtimes only cover trips with a time, and streaks only cover exact dates (`without_exact_day` counts the rest).

Build a first version and let them react to it. Expect several rounds, because that's the fun part.

## 5. Build and check

Write `work/cards.json`, then:

```bash
python3 -I SKILL_DIR/scripts/build.py work/cards.json work/stats.json work/index.html
```

Most people will open it on a phone, so check that first:

```bash
python3 SKILL_DIR/scripts/check.py work/index.html work/shots
```

Look at `phone.png` and `computer.png`. Scrolling up to about 150 pixels on a phone is fine, since a "More" button appears. Past that, shorten lists and captions or split the card. Fix any "hard to read" color warning from `build.py`. Check each title and caption against `stats.json`, including sums, weekdays and superlatives, because a wrong claim about someone's own year is the first thing they notice.

Publish the page as a private artifact if that's possible here, otherwise send the HTML file. Say what was dropped or merged and what is still uncertain.

## 6. Update

People remember things in waves. Edit `tickets.csv`, `decisions.json` or `cards.json`, rerun both scripts, and republish to the same link. After each change, reread the captions: a new trip can break a streak, a ranking or an "every" claim. If the year isn't over, give the end date on the last card.

## 7. Keep it for next year

When the numbers are final, zip `tickets.csv`, `decisions.json`, `stats.json` and `cards.json` as `my-year-in-movies-<year>-data.zip` and send it to the person to keep. Ticket apps drop old history and working files don't last, so this may be the only corrected record of the year.

If the person has last year's zip, start from it. Add `--previous last-year/stats.json` to the step 2 command to get last year's corrected figures, theater trips included, under `previous_wrapped`. Prefer those to `last_year`, which is the raw diary. For a partial year, compare month by month instead of totals. Reuse last year's `cards.json` for palette and favorite cards, but choose the story again, since the same twelve findings two years running aren't a story.

Suggest saving ticket history every few months.

## Privacy

Exports hold an email address, private notes and other people's names. The data zip is for the person only, never something to share with the page or this skill. Put only what a card shows on the page. Leave out companions' names, order numbers and barcodes. Draw original art and use no studio posters, characters or logos. Ask before naming or showing children, and suggest first names or initials for a page that will be shared.
