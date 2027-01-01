# Bellingcat Challenge #53 — Final Approach

- **Answer:** `SK215`
- **Series:** Puzzling Postcards
- **Source:** [Oceans of Evidence](https://bellingcat-challenges.beehiiv.com/p/oceans-of-evidence) — Bellingcat Challenge Newsletter, 2025-10-06
- **Original challenge:** https://challenge.bellingcat.com/challenge/53
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

“A Final Approach” was solved by [Effenok](https://medium.com/@effenok/bellingcat-challenges-final-approach-85cb045502d5). In a very nicely structured breakdown they explain what features they looked at to determine the photo must have been taken close to an airport in Norway. They looked for similar road constellations directly by the runway on satellite imagery, and found a good match near Kristiansand Kjevik Airport. To determine what flight this was they had to find the approximate time the photo was taken.

They suggested checking this video by Benjamin Strick, where he explains estimating the time in videos or photos based on the shadows. Using the Suncalc tool, they determined that the flight must have been between 14:00 and 15:00. Checking the SAS flight schedule for Tuesdays they managed to find the correct flight number.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
