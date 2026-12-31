# Bellingcat Challenge #93 — Point of Origin

- **Answer:** `Покровська, North`
- **Series:** After the Blast
- **Source:** [Editing Errors: 96-100](https://bellingcat-challenges.beehiiv.com/p/editing-errors) — Bellingcat Challenge Newsletter, 2026-07-06
- **Original challenge:** https://challenge.bellingcat.com/challenge/93
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

For the ‘Point of Origin’ challenge, the ‘[Clear Cast](https://medium.com/@clearcast/bellingcat-after-the-blast-challenge-point-of-origin-june-2026-4536d34c9d64)’ blog provided a great breakdown of the solution (impressive as they note it was the first Bellingcat challenge they had undertaken). The challenge can be broken into two sections, identifying the location and then finding the direction that the munition was fired from. Using Google Lens, the AI overview repeatedly suggested to Clear Cast that the sculpture in the background is located in the Zaporizhzhia region of Ukraine. Going through photos of churches in this region, Clear Cast found one that matched the image. Assessing the direction the munition came from can be approached in more than one way. [Nezr Kaan](https://nezrkaan.com/writeups/point-of-origin) noted that one section of the crater shows uplifted asphalt, which tells us something about the direction of the munition.

The Clear Cast blog takes another approach and looks at the markings around the crater. Dirt and fragmentation form an arrow shape where the tail of the arrow indicates the direction from which the weapon was fired, according to [Global Security’s Crater Analysis and Reporting](https://www.globalsecurity.org/military/library/policy/army/fm/6-121/FM612_92.HTM).

Both Nezzr Kahn and Clear Cast managed to correctly conclude that the munition came from the North, despite approaching things in different ways.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
