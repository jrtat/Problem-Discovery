# Bellingcat Challenge #46 — Failed to Detonate

- **Answer:** `Type1 Fuze`
- **Series:** Hidden Hazards
- **Source:** [Puzzling Postcards](https://bellingcat-challenges.beehiiv.com/p/puzzling-postcards) — Bellingcat Challenge Newsletter, 2025-09-01
- **Original challenge:** https://challenge.bellingcat.com/challenge/46
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

For “Failed to Detonate”, we’ve turned to the blog [OSINT Expedition](https://medium.com/@osinttrails/failed-to-detonate-a-bellingcat-challenge-c93cdd5dabe3). They started the identification process by translating the engraving on the device. Google Translate suggested “one pomegranate”, but anyone who entered that answer would have found out that it’s not quite what we were looking for. They then searched the CAT-UXO database, filtering the results for EO of Chinese origin and visually comparing similar fuzes. Several candidates matched, including the “Type 1 Special” and “Type 1 Fuze (PD)”. After trying multiple names, “Type 1 Fuze” was accepted as correct.

[Dam Coffee](https://medium.com/@dam_coffee/bellingcat-challenge-small-but-deadly-ec92ebe9ff65) began “Small but Deadly” by noting the Ukrainian domain (.ua) in the image description. A reverse image search led them to the image in a Ukrainian Wikipedia article that identified the submunitions as 9H210 or 9H235. Close inspection of the image confirms that the item is marked “9H235”. After recognising that the Cyrillic "H" corresponds to "N" in the Latin alphabet, they managed to find the correct answer: 9N235.

In “Among the Roots”, [Sindre Langmoen](https://medium.com/@sindre_langmoen/bellingcat-open-source-challenge-3-among-the-roots-57449acf703f) hypothesised that the photo depicted a metallic anti-tank mine based on size and appearance. They initially dismissed the PMN anti-personnel mine due to its plastic material and band, but eventually revisited it after browsing CAT-UXO’s database of landmines used in Ukraine. The mine wasn’t easily recognisable because it was covered in dust in the challenge photo.

For “Target Not Required”, [Dam Coffee](https://medium.com/@dam_coffee/bellingcat-challenge-small-but-deadly-ec92ebe9ff65) began by analysing the visual clues and context information from the photo. This approach is consistent in all their blogs and offers a great reference for anyone looking to improve how they structure their investigations. The initial analysis helped narrow down the search in databases like including the [Basic Identification of Ammunition in Ukraine](https://www.bulletpicker.com/pdf/Basic-Identification-of-Ammunition-in-Ukraine-8-0-English.pdf), where they successfully found a visual match.

[Ronn13_OSINT](https://medium.com/@Ronn13_OSINT/bellingcat-open-source-challenge-walkthrough-larger-than-you-think-3575c687345a) found that the distinct u-shaped external component stood out in “Larger Than You Think”. He used a reverse image search to find visual matches; he tried Google first, but Yandex proved more useful. After identifying a likely candidate, he confirmed the match using the [Open Source Munitions Portal](https://osmp.ngo/resources/glossary/), landing on the correct model: Kh-101. Ronn13_OSINT emphasises the importance of cross-referencing different sources for accuracy.

Rather watch someone tackle the challenges? Last month, Youri van der Weide joined our livestream! You can see how he managed with the puzzles here:

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
