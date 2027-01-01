# Bellingcat Challenge #105 — Not in Kansas

- **Answer:** `Mount Remarkable`
- **Series:** Off Grid
- **Source:** [Orbital Viewpoints: 106 - 110](https://bellingcat-challenges.beehiiv.com/p/orbital-viewpoints-106-110) — Bellingcat Challenge Newsletter, 2026-09-07
- **Original challenge:** https://challenge.bellingcat.com/challenge/105
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

For ‘Not in Kansas’, we turn to DamCoffee’s [Medium](https://medium.com/@dam_coffee/bellingcat-challenge-not-in-kansas-4fce2a1fe970) write-up. They thought the challenge photo must have been taken in a desert, but a reverse image search suggested Mars. Shifting their attention to outer space, DamCoffee used an interactive map from the [European Space Agency](https://www.esa.int/Science_Exploration/Space_Science/Mars_Express/An_interactive_map_to_explore_Jezero_crater) to explore the Jezero Crater. This search produced no matches, so they turned to the metadata and found the original filename. The filename included the day the photo was taken, and that it was captured by Curiosity’s Mastcam Right camera. Using NASA’s Curiosity rover [map](https://science.nasa.gov/mission/msl-curiosity/location-map/#map), they found that the rover was near the prominent feature Mount Remarkable on the relevant day.

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
