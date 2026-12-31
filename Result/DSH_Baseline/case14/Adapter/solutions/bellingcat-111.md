# Bellingcat Challenge #111 — Country Collapse

- **Answer:** `Zairie`
- **Series:** Data Digging
- **Source:** [Creative License: 115 - 117](https://bellingcat-challenges.beehiiv.com/p/creative-license-115-117) — Bellingcat Challenge Newsletter, 2026-11-02
- **Original challenge:** https://challenge.bellingcat.com/challenge/111
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

[Edwin Rietberg](https://www.edwinrietberg.nl/blog/2026/10/12/489/) points out that ‘Country Collapse’ included a hint to look beyond the [Wayback Machine](https://web.archive.org/) and translate the word archive into Portuguese. On the website of the Portuguese national archiving [service](https://arquivo.pt/), he looked up the domain for Lisbon’s world fair using a wildcard ([https://www.expo98.pt/pt/](https://www.expo98.pt/pt/)*), Which returned a large number of archived pages of the website. [Petr Zuikov](https://www.linkedin.com/in/petr-zuikov/) also found this maze of archived web pages and eventually landed on the “participants” page, which contains the full list of participating countries as of November 1996. One of the country’s names is misspelled (Zairie), and the country was renamed the Democratic Republic of the Congo in 1997.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
