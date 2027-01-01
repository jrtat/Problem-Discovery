# Bellingcat Challenge #60 — Zombies!

- **Answer:** `07105 07116 13101 13105`
- **Series:** Oceans of Evidence
- **Source:** [Shifting Perspectives](https://bellingcat-challenges.beehiiv.com/p/shifting-perspectives) — Bellingcat Challenge Newsletter, 2025-11-03
- **Original challenge:** https://challenge.bellingcat.com/challenge/60
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

For ‘Zombies!’, [Effenok](https://medium.com/@effenok/bellingcat-challenge-zombies-9bf64513e603) first identified the location depicted in the challenge photo. Then they used GFW to identify vessels named Brave M that were active around the dates in the challenge. One vessel with this name was present at the location and on the dates of the photo in the challenges. The IMO number of this ship is 9213301 - this number is a unique identification number for a ship. They then started to look for the original vessel that used the same IMO number before it was dismantled. Googling the IMO number and “broken up” “filetype:pdf” (this allows you to search specifically for PDF documents), they found a ship called Prada, which was sold for demolition. The timing matched the challenge description. In the Bellingcat [toolkit](https://bellingcat.gitbook.io/toolkit) they then found a tool that could be used to check for the vessel’s detention records. Using [Tokyo MOU’s PSC Database](http://www.tokyo-mou.org/), they found the deficiency codes that caused the detention.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
