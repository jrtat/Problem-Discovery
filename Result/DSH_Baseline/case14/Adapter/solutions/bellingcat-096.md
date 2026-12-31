# Bellingcat Challenge #96 — Corn Conundrum

- **Answer:** `Molino de Nixtamal Montserrat`
- **Series:** Editing Errors
- **Source:** [Off Grid: 101 - 105](https://bellingcat-challenges.beehiiv.com/p/off-grid-101-105) — Bellingcat Challenge Newsletter, 2026-08-03
- **Original challenge:** https://challenge.bellingcat.com/challenge/96
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

For the ‘Corn Conundrum’ challenge, [Faaiz K blogged](https://medium.com/@faaizkaleem/bellingcats-july-challenges-corn-conundrum-cc768a848ea2) about how they quickly spotted the image had been altered. They used[Forensically,](https://bellingcat.gitbook.io/toolkit/more/all-tools/forensically)a collection of web-based image and forensic tools that can identify altered images, to check if details have been tampered with. The name of the company on the van stood out, which suggests that it might not be the original name.

Forensically image analysis

But there was also an address on the car which hadn’t been altered.

Checking Google Maps and other map providers, did not reveal any details about the business at this location. But just before Faaiz started to consider other approaches, they spotted the same van on Google Streetview. It was parked just metres away from the address and included the original text written on the side of the door.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
