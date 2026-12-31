# Bellingcat Challenge #104 — False Front

- **Answer:** `25.792, -80.859`
- **Series:** Off Grid
- **Source:** [Orbital Viewpoints: 106 - 110](https://bellingcat-challenges.beehiiv.com/p/orbital-viewpoints-106-110) — Bellingcat Challenge Newsletter, 2026-09-07
- **Original challenge:** https://challenge.bellingcat.com/challenge/104
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

‘False Front’ is a photo taken straight from a Bellingcat investigation. The investigation narrows down the general area, but to pinpoint the exact coordinates [Zetroc Leirbag](https://docs.google.com/document/u/0/d/1bPB6jt2IuPztR9LnRLENDW5emBuoW0KltS5R-ttLhuk/edit) had to take a different approach. Checking the metadata proved to be a dead end, so he turned to the vegetation. The plants in the background were identified using Google Lens and a [plant identification website](http://plantidentifieronline.com/). The two tools suggested slightly different species, but both are mainly found in Florida, according to [iNaturalist](https://www.inaturalist.org/). Combined with the Bellingcat investigation, this gave a good indication of the region to search.

Zetroc then used [Overpass Turbo](https://bellingcat.gitbook.io/toolkit/more/all-tools/overpass-turbo), a tool for querying OpenStreetMap data. He wrote a query with the help from an AI assistant that identified 24 bridges with matching features in Florida and found one good match. Although the number painted on the bridge was different, Google Street View shows the bridge that matches the photo just down the road.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
