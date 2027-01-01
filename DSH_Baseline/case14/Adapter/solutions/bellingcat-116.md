# Bellingcat Challenge #116 — Rendered Rendering

- **Answer:** `210000`
- **Series:** Creative License
- **Source:** [The December Daily](https://bellingcat-challenges.beehiiv.com/p/the-december-daily) — Bellingcat Challenge Newsletter, 2026-12-01
- **Original challenge:** https://challenge.bellingcat.com/challenge/116
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

In the ‘Rendered Rendering’ challenge, [Zetroc Leirbag](https://medium.com/@zetrocleirbag/bellingcat-challenge-116-rendered-rendering-how-a-video-game-screenshot-became-a-trip-through-b780a2b590e2) began by reverse image searching the picture that was described in the challenge as being from a historical video game. The Google AI overview response included a clue about the large stone that could be seen beside the house. Google identifies it as a carriage bumper – stone blocks placed at building corners in medieval towns to prevent horse carriages from scraping the walls when turning. But to find more information about the specific location, Zetroc had to turn to the video game's dedicated fans. One [website](http://kingdomcompare.com/) had compiled a dataset of hundreds of real life locations of rendered buildings featured in the game. After 20 minutes of scrolling, Zetroc found a building that appeared to match the one featured in the challenge in the Czech town of Kutná Hora. Google Maps shows the building had indeed been renovated in 2018. To find more details, Zetroc turned to the Kutná Hora city procurement portal and discovered the municipality had subsidised the renovation to the tune of 80.000 Czech koruna.

The original building in the Czech town of Kutná Hora, used to create the digital render featured in the game: ‘_Kingdom Come: Deliverance’_

They used Google Dorking methods to find out more, searching: "Orelská" "272" "Kutná Hora" ("80 000" OR "80000" OR "80,000") (filetype:pdf). The first result was a pdf file detailing all the costs involved in the 2018 renovation, providing the full answer to the challenge.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
