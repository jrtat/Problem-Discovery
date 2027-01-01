# Bellingcat Challenge #89 — Rainbow Vision

- **Answer:** `B789`
- **Series:** Above and Beyond
- **Source:** [After the Blast](https://bellingcat-challenges.beehiiv.com/p/after-the-blast) — Bellingcat Challenge Newsletter, 2026-06-01
- **Original challenge:** https://challenge.bellingcat.com/challenge/89
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

In ‘Rainbow Vision’, we again find a photo taken from a plane window, but there’s one notable difference from the other photo, the rainbow glare across the photo. To get started, in the metadata of the photo [Faaiz Kaleem](https://medium.com/@faaizkaleem/bellingcats-may-challenges-rainbow-vision-338ee7c79cf9)found a date and timestamp. Identifying the city was also straightforward; reverse image searching suggested Chicago. Searching for information about plane windows showing a ‘rainbow hue’ provided a crucial hint. The results pointed to the Boeing 787 Dreamliner, the plane known to have this rainbow feature. This narrowed down the search results in FlightRadar24, leading to the correct ICAO code.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
