# My Year in Movies

Turn a year of movie-watching into a swipeable set of cards you can send to friends, ending on one made to be screenshotted.

![Example cards for an invented person, Mia](assets/example.png)

## Use it

Start a new chat and say something like:

- "Make my year in movies for 2026" and attach your Letterboxd export
- "Make a year in review from these ticket screenshots"
- "We watched about a dozen movies as a family this year. Help me make a recap"

Claude gathers what you have, asks about anything that looks off (double tickets, unfinished films, missing trips), then builds the page. You can keep changing it until it feels like yours.

## What it accepts

Any one of these is enough:

- Letterboxd, IMDb or Trakt exports, or streaming history as a CSV
- Theater tickets: app screenshots or recordings, wallet passes, order emails
- A spreadsheet, or a list typed from memory

Ratings, reviews and exact dates are all optional. It works for one person, a couple, a family or a club, at home or in theaters, and in any language.

## What you get

- A single web page that works on phones and computers
- Charts, rankings, review quotes, photos and small original drawings, chosen to suit your year
- Seven color sets and several themes
- A zip of your corrected data to start from next year

## What it runs, and your privacy

- Python scripts that read the files you provide and write the results to a working folder. They use only the standard library and send nothing over the network.
- `sheets.sh` uses ffmpeg, if it is installed, to turn a screen recording into pictures.
- `check.py` is optional and uses Playwright and Chrome, if they are installed, to take pictures of the finished page.
- The finished page loads two fonts from Google Fonts when someone opens it. It has no tracking and collects nothing.
- Claude may search the web if you ask for outside facts, such as national moviegoing figures.

Exports and the data zip can hold personal details, such as your email address, seats and dates. Keep them private. Only the finished page is meant for sharing.

## Not affiliated

This is an independent project. It is not connected to Letterboxd, IMDb, Trakt or any theater chain, and their names belong to their owners.

## License

MIT
