# Bellingcat Challenge #92 — Charge Size

- **Answer:** `4.75`
- **Series:** After the Blast
- **Source:** [Editing Errors: 96-100](https://bellingcat-challenges.beehiiv.com/p/editing-errors) — Bellingcat Challenge Newsletter, 2026-07-06
- **Original challenge:** https://challenge.bellingcat.com/challenge/92
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

The ‘Charge Size’ challenge was a follow-up to ‘Shattered Glass’. Here we needed to find the minimum amount of TNT required to shatter windows 30 meters away. There are some online tools available that can help answer this question, like [this](https://unsaferguard.org/un-saferguard/kingery-bulmash) one from the UN. In the calculator option of this tool, you can add the type of explosive, the charge weight and the range. From the previous challenge question we know that the minimum kPa to shatter glass is 7. Testing different values in the calculator allows us to see that you need at least 4.75 kg of TNT to shatter windows at this distance.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
