# Bellingcat Challenge #112 — In the Game

- **Answer:** `57-16-12`
- **Series:** Data Digging
- **Source:** [Creative License: 115 - 117](https://bellingcat-challenges.beehiiv.com/p/creative-license-115-117) — Bellingcat Challenge Newsletter, 2026-11-02
- **Original challenge:** https://challenge.bellingcat.com/challenge/112
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

The exercise ‘In the game’ made use of some material from a 2024 [Bellingcat investigation](https://www.bellingcat.com/news/2024/03/30/kinahan-cartel-wanted-narco-boss-exposes-whereabouts-by-posting-google-reviews/) into the Kinahan cartel. But [Zetroc Leirbag](https://medium.com/@zetrocleirbag) managed to solve the challenge without even reading the article. To find the website linked to cartel boss Christy Kinahan, they used Google Dorking and searched for: "Christy Kinahan" "website" "online" before:2024-03-30”. The results included publications about Kinahan’s web domain ([Christopher-Vincent.com](http://christopher-vincent.com/)), 13 snapshots of which they found in the Wayback machine. Zetroc used a custom command line tool to search for the email address in the archived web pages. Then they used the tool [OSINT.ly](http://osint.ly/) to search for the gmail address and found a publicly available Google Maps account, which includes reviews from around the world, including some in Lisbon. Zetroc found the date that the photo was taken in the metadata of the image, using a tool called[ExifTool](https://bellingcat.gitbook.io/toolkit/more/all-tools/exiftool). But the football game that’s playing in the background is also a good way to narrow down the date the image was captured.

_The photo included in Kinahan’s Google Maps review of a tapas restaurant in Lisbon._

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
