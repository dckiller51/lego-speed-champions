# My LEGO collections

[![Open the page](https://img.shields.io/badge/Open_the_page-GitHub_Pages-d01012?style=for-the-badge&logo=github)](https://dckiller51.github.io/lego-speed-champions/)
[![Sets](https://img.shields.io/badge/sets-112-ffcf00?style=flat-square)](https://dckiller51.github.io/lego-speed-champions/)
[![Years](https://img.shields.io/badge/years-2015%20%E2%86%92%202027-1d1d21?style=flat-square)](https://brickset.com/sets/theme-Speed-Champions)
[![Languages](https://img.shields.io/badge/languages-EN%20%C2%B7%20FR%20%C2%B7%20DE%20%C2%B7%20ES%20%C2%B7%20IT-2c6cd0?style=flat-square)](https://dckiller51.github.io/lego-speed-champions/)
[![Mobile](https://img.shields.io/badge/mobile-friendly-0b7a3b?style=flat-square)](https://dckiller51.github.io/lego-speed-champions/)
[![Last commit](https://img.shields.io/github/last-commit/dckiller51/lego-speed-champions?style=flat-square)](https://github.com/dckiller51/lego-speed-champions/commits)
[![GitHub Sponsors](https://img.shields.io/github/sponsors/dckiller51?style=flat-square&logo=githubsponsors&label=Sponsors)](https://github.com/sponsors/dckiller51)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-support-ff5e5b?style=flat-square&logo=kofi&logoColor=white)](https://ko-fi.com/dckiller)

A simple, phone-first page to track your LEGO® collections. The home screen lists each collection:

- **LEGO Speed Champions**: every set from 2015 to 2027.
- **LEGO Technic cars and motorcycles**: cars, motorcycles, buggies and 4x4s from 2015 to 2027 (no trucks, machines, Monster Jam or tracked vehicles).

## Features

- Every set grouped by year, with photos, set number, release date and launch price, plus the official scale when LEGO gives it (Technic).
- An "I have it" button for each set you own, with a field for the price you paid.
- Counters for owned sets, collection percentage, total spent and value at launch price.
- Filters (owned, missing, wishlist, by theme such as F1, racing, rally, movies or motorcycles, by year) and search by name or number.
- A wishlist (the heart) with its total cost at launch price.
- Savings compared with the launch price, overall and per set.
- Official LEGO photo galleries: tap a picture to browse them full size.
- A barcode scanner to check in store whether you already own a set.
- Export and import of your collection as a JSON file, to back it up or move it to another device. On a phone, "Share" sends it to Google Drive, email or a messaging app.
- Available in English, French, German, Spanish and Italian. The page follows your browser language and remembers your choice.
- Installable on your home screen and usable offline.
- The set lists are updated every week from Brickset by a GitHub Action. New Speed Champions sets are added automatically; new Technic sets are listed in the Action summary so you can pick the cars and motorcycles by hand.

## Adding a collection

Each collection is a file in the `collections/` folder (`speed-champions.json`, `technic.json`). To add one without touching the code:

1. Copy an existing file, for example `collections/technic.json`, to a new name.
2. Change `id` (same as the file name), `key`, `wishKey` and `eanKey` (unique storage keys, never reused), `color`, and the texts `name`, `title`, `sub` and `credit` (one per language).
3. Replace `sets`: one set per line with `n` (number), `name`, `date` (`YYYY-MM`), `rrp` (launch price in euros, or `null`), and optionally `scale`, `ean` (barcodes) and `theme` (`f1`, `race`, `super`, `rally`, `film`, `moto` or `other`).
4. Add the `id` to `collections/liste.json`, where it should appear on the home screen.
5. Optionally set `brickset.theme` so the weekly Action fills in prices, dates and barcodes.

The page loads these files, so it works on GitHub Pages or any local web server, not by opening `index.html` straight from disk.

## Privacy

Your collection is stored only in your own browser. Nothing is sent to GitHub or anywhere else: every visitor sees only their own sets.

## Sources

Set lists, dates, recommended retail prices and photos: Brickset ([Speed Champions](https://brickset.com/sets/theme-Speed-Champions), [Technic](https://brickset.com/sets/theme-Technic)) and LEGO.com.

LEGO®, Speed Champions and Technic are trademarks of the LEGO Group, which does not sponsor or endorse this page.

## Support

If you like this page, you can support me on [GitHub Sponsors](https://github.com/sponsors/dckiller51) or [Ko-fi](https://ko-fi.com/dckiller).
