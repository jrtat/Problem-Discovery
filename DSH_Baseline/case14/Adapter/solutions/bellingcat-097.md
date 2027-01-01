# Bellingcat Challenge #97 — Losing Focus

- **Answer:** `Il Pane di San Saba`
- **Series:** Editing Errors
- **Source:** [Off Grid: 101 - 105](https://bellingcat-challenges.beehiiv.com/p/off-grid-101-105) — Bellingcat Challenge Newsletter, 2026-08-03
- **Original challenge:** https://challenge.bellingcat.com/challenge/97
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

[Nakanishi](https://medium.com/@tackle2/writeup-editing-errors-c0354669b6ef) tried several approaches to solve the ‘Losing Focus’ challenge. After reverse image searching and upscaling the image without success, they took a closer look at the filename. The 30x40 image size stood out, suggesting it was a resized version of the original image. By manually modifying the URL and removing 30x40, they were able to access a higher-resolution version. In this version, the name of the coffee shop was clearly readable.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
