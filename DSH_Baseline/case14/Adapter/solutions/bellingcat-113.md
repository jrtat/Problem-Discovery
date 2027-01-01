# Bellingcat Challenge #113 — Anonymous Edits

- **Answer:** `Pedro Mexia`
- **Series:** Data Digging
- **Source:** [Creative License: 115 - 117](https://bellingcat-challenges.beehiiv.com/p/creative-license-115-117) — Bellingcat Challenge Newsletter, 2026-11-02
- **Original challenge:** https://challenge.bellingcat.com/challenge/113
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

The next exercise, ‘Anonymous Edits’, was tackled by [Alp](https://alpakciger.substack.com/p/tracking-internal-edits-deconstructing). Their first step was to establish who Portugal’s president was in 2016 (Marcelo Rebelo de Sousa). They then turned to the [RIPE database](https://www.ripe.net/manage-ips-and-asns/db/), a public registry that stores administrative details for Internet number resources. This tool can be used to look up IP addresses, including those associated with networks operated by the Presidência da República. Wikipedia edits can be made anonymously but the MediaWiki engine publicly logs the editor’s IP address. Alp examined all historical revisions from the IP address for the president’s office and found that the most modified Wikipedia article in 2016 was about presidential consultant and writer, Pedro Mexia.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
