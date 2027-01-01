# Bellingcat Challenge #58 — Frozen Assets

- **Answer:** `161132`
- **Series:** Oceans of Evidence
- **Source:** [Shifting Perspectives](https://bellingcat-challenges.beehiiv.com/p/shifting-perspectives) — Bellingcat Challenge Newsletter, 2025-11-03
- **Original challenge:** https://challenge.bellingcat.com/challenge/58
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

‘Frozen Assets’ was also solved by [Ronn13_OSINT](https://medium.com/@Ronn13_OSINT), who started off with a reverse image search to discover the location of the satellite photo. They then used [Copernicus browser](https://browser.dataspace.copernicus.eu/?zoom=5&lat=50.16282&lng=20.78613&themeId=DEFAULT-THEME&demSource3D=%22MAPZEN%22&cloudCoverage=30&dateMode=SINGLE) to find the date listed in the challenge and confirmed the location of the photo to Vladivostok, Russia. With a search query derived from the challenges prompt, he found a website about US sanctions related to the delivery of power modules to Russia’s Arctic LNG 2 project. The US Department of State website listed sanctioned vessels and their IMO numbers. The IMO number could be entered into the Russian Maritime Register of Shipping, which confirmed the vessel’s current name and its registration number.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
