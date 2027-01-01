# Bellingcat Challenge #91 — Shattered Glass

- **Answer:** `7`
- **Series:** After the Blast
- **Source:** [Editing Errors: 96-100](https://bellingcat-challenges.beehiiv.com/p/editing-errors) — Bellingcat Challenge Newsletter, 2026-07-06
- **Original challenge:** https://challenge.bellingcat.com/challenge/91
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

In ‘Shattered Glass’, the goal was to find the minimum peak overpressure required to shatter glass after an explosion. On our Discord server, a user shared a [resource](https://www.epa.gov/cameo/aloha-software) explaining a method called the ALOHA (Areal Locations of Hazardous Atmospheres) Default Overpressure Levels of Concern. This program identifies threshold levels of pressure from a blast wave, usually the pressure above which a hazard may exist. It states that 1.0 pounds per square inch (psi) is the minimum level to shatter glass. Converting psi to kilopascal (kPa) gives you the correct answer.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
