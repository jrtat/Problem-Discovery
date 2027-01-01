# Bellingcat Challenge #70 — The Frozen North

- **Answer:** `8904434`
- **Series:** Archive 2025
- **Source:** [Coded Landscapes](https://bellingcat-challenges.beehiiv.com/p/coded-landscapes) — Bellingcat Challenge Newsletter, 2026-02-02
- **Original challenge:** https://challenge.bellingcat.com/challenge/70
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

The blog [El Rincón de Potas](https://elp0t4s.wordpress.com/2025/12/27/%F0%9F%A7%8A-desafio-osint-the-frozen-north/) describes how to solve ‘The Frozen North’. Beginning with the environmental clues and port infrastructure in the photo, it suggests a remote Arctic location. Using AI-assisted leads, they cross-referenced different mapping tools like Google Earth, Sentinel Hub, and Planet Explore to confirm the site as the Nagurskoye base in Franz Josef Land. The next step, identifying the vessel, required them to make use of the date that was embedded in the file name of the challenge picture. When checks in maritime databases such as MarineTraffic and VesselFinder proved to be inconclusive, they leveraged geopolitical context. As it’s a Russian military base, it was assumed the vessel was likely Russian. Filtering for general cargo ships in a [sanctions database](https://war-sanctions.gur.gov.ua/) provided a ship with matching features.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
