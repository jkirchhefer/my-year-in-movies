# Cards

`cards.json` drives `scripts/build.py`:

```json
{"title": "Sam's 2026 in movies", "palette": {"main": "#b9152c"}, "cards": [
  {"type": "cover", "title": "Sam's 2026 in movies", "subtitle": "140 watches. 31 theater trips. One year."},
  {"type": "calendar", "title": "You watched something on 118 days", "facts": [["12 days", "longest streak, May 3 to 14"]]},
  {"type": "summary", "title": "Sam's 2026 in movies", "facts": [[140, "watches"]], "lines": [["Movie of the year", "..."]], "note": "January 1 to December 30, 2026."}
]}
```

`links` is optional: {"Film title": "https://boxd.it/..."} makes that title tappable wherever it appears. Use the film links in the export's `watched.csv`, not the `diary.csv` ones, which open the person's own entries.

Draw tile art yourself, from an object or idea in the film. Don't copy posters, stills, logos or characters. The person's own photos are welcome.

`palette` is optional. Use a name (`marquee`, `midnight`, `rose`, `forest`, `noir`, `ocean`, `candy`) or your own six-digit hex colors: `main`, `second`, `accent`, `pop` (light) and `ink` (dark). To change one color of a set: `{"preset": "noir", "accent": "#ff5a4f"}`. The build warns if text would be hard to read.

`lang` sets the page language, and `labels` replaces built-in words: `months` (12, separated by spaces), `days` (7), `back`, `next`, `again`, `more`, `theater`, `home`, `none`, `stars`, `was`, `shot` (the "Tap for a clean screenshot" hint), `noon`, `midnight`, and `clock24` ("yes" for 19:00 style times).

A cover takes `"scene": "home"` for a living room instead of a theater.
Every type except cover and summary also takes `intro`, `facts` ([[big, label]]), `quote` ([text, source], or a list of them), `note` and `tone` ("a" main, "b" light, "c" second; they rotate by default).

| type | draws | fields |
|---|---|---|
| calendar | the year as a grid of days | from stats; `home_label` |
| bars | labelled totals | `rows` [[label, n]]; default theaters |
| meter | a sequence of values, such as a franchise's ratings | `rows`, `max` (5 for stars) |
| clock | every showtime by weekday and hour | from stats |
| seats | seat map with counts | from stats; `seats_across` (10) |
| histogram | star ratings | from stats |
| columns | big number, heading and list, side by side | `columns` [{big, heading, items}] |
| pairs | two-column list, such as film and format | `rows` [[left, right]] |
| ranks | a top ten, with an optional second list | `items`, `side` {heading, items} |
| tiles | a wall of small illustrated tiles, with an optional second list | `items` [{title, art (inline SVG)}], `side` {heading, items} |
| quotes | several review lines | `quotes` [[text, source]] |
| compare | this year against last | `heads`, `rows` |
| months | paired bars, last year against this one | from stats; `before`, `after` |
| shift | old rating to new rating, one row per film | `rows` [[film, old, new]]; default `changed_ratings` |
| spread | every film as a dot by rating, standouts lit and named | `rows` [{label, aside, ratings [[stars, n]], from, standouts, top}] |
| stars | average ratings as filled stars | `rows` [[label, average]] |
| crowd | one small ticket per trip, `lit` of them highlighted | `count`, `lit`, `columns` |
| frames | film prints as a strip of film | `rows` [[film, format]], `hot` [formats] |
| cans | stacks of film cans, one per film | `columns` [{big, heading, count, text, win}] |
| credits | every film as rolling end credits, lovely for a small year | from stats; or `rows` [title] |
| timeline | dated stops down a line, such as one actor's films | `rows` [{when, title, quote}] |
| text | title, intro, facts, quote | none |

## Ideas, strongest first

`style` changes the look: quotes take "bubbles" or "board" (a marquee), columns take "screens" (with a `ratio` each).

Prefer a card that draws the finding to one that lists it. Use a card only if the data has something to say. A title states the finding ("Tuesday was movie night"), not the topic ("Weekdays").

- **Volume:** days with a film, streak, biggest and smallest month.
- **Best of the year:** from their own ranked list if the export has one in `lists/`, otherwise by rating. Keep this year's releases apart from older films they found this year.
- **Marathon:** a franchise or director in a short run, with the ratings in order.
- **Hot takes:** their own review lines that go against consensus. People like these most, so put short quotes on other cards too.
- **Ratings:** what five stars had in common, how ratings changed on a rewatch (`changed_ratings`), theater against elsewhere.
- **Theaters:** favorite theater, showtimes, film prints and premium formats, seats, solo or with company.
- **Changed their mind:** films rated higher or lower on a rewatch, old and new stars side by side, with what they said.
- **Exceptions:** the standouts in genres they usually rate low. More telling than a list of favorite genres.
- **Taste:** genre, country, studio, era, most-watched director or actor. The export has none of these, so tag them yourself, count in code, and say on the card or in chat that the tags are yours.
- **Against last year:** `last_year` in stats, cut off at the same date.
- **Against everyone:** current moviegoing figures. Search for them and give the source.
- **Their own season:** a phase they named or a person they followed all year, as a dated timeline with their first and last words on it.
- **The audience:** strangers, overheard lines and crowd reactions from their reviews, as speech bubbles.
- **Movie type:** a playful label made from three or four of their real habits.
- **Together:** who watched with whom, whose picks won, what everyone agreed on (`groups.with`).
- **Comfort films:** what they went back to, and when.
- **Around the world:** countries or languages (`groups`), with one film to stand for each.
- **Life around the movies:** the trip, the snow day, the new baby, the first date. Only what the person brings up.
- **Nearly:** what they meant to see and didn't, as next year's list.
- **Bookends:** first and last watch.

Always end on the `summary` card: two to four `facts`, two to five short `lines` and a one-line `note`. `check.py` says if it is too tall for one screen.

## Photos

`{"type": "photos", "title": ..., "photos": [{"src": "photos/lobby.jpg", "alt": ..., "caption": ..., "time": "5:03", "ratio": 1}]}` takes one to four pictures. With three, give the first a wide `ratio` such as 1.6. Any facts or quote card can take one picture beside its text as `"snapshot": {...}` with the same fields.

- Use the person's own photos. Apply EXIF rotation, crop, resize to about 900px and re-save so location data is dropped. Keep them in `photos/` beside `index.html` and publish them with it.
- Match photos to trips by capture time or by what they show. If the date is unknown, use a neutral caption and ask; never attach a photo to a trip on a guess.
- Friends' faces are theirs too: remind the person to check with them before sharing the page.
- Leave out anything they may not want strangers to see, and say what was left out.

`tiles` also takes `"groups": [{"heading": "New", "items": [...]}, {"heading": "Older", "items": [...]}]` in place of `items`, for two short rankings on one card.

## Pictures and themes

- `"art": {"svg": "<svg ...>", "tile": true, "at": "title"}` on any card puts a small original drawing beside the title, or beside the quote with `"at": "quote"`. Same rules as tile art: no logos, characters or poster copies.
- `"theme": "night"` (blood dripping down the card, good for horror; give it the cream tone "b") or `"fire"` (flames, good for hot takes with `"style": "bubbles"`).
- Lighter themes: `"hearts"`, `"space"` (dark with stars), `"snow"` (use tone "a" or "c"), `"confetti"`. One to three themed cards in a deck is enough.
- `histogram` takes `"big_stars": 5` for a row of large stars.
- `leaders` compares up to three groups, such as studios: `columns` of `heading`, `average`, `ratings` (sorted high to low), `text`, and `best: true` to light the first frame.

**What counts as this year's movie:** Letterboxd often dates a film by its festival premiere. Ask the person which rule they use (such as the first wide theatrical release where they live), or follow their own yearly ranked list, and state the rule in the card's note.

**Year-over-year numbers:** `"changes": [{"now": 62, "was": "117", "dir": "down", "label": "days with two or more"}]` on any card shows an arrow beside each number. `dir` is `up`, `down` or `swap` (for a change with no direction, such as top day).

**More types:** `stacked` shows a total per month split in two: `rows` of `["J", part, total]` and two `labels` (the part, then the rest). `countup` lists numbered watches, good for a milestone or a marathon: `rows` of `n`, `title`, `rating`, `quote`, and `hit: true` on the milestone.

A `photos` card can carry `"side_quote": [quote, film]` beside the pictures. Four facts on a card sit in equal centered columns; keep them about the same length.
