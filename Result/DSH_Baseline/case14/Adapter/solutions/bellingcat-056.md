# Bellingcat Challenge #56 — Strait Through

- **Answer:** `MZBEW`
- **Series:** Oceans of Evidence
- **Source:** [Shifting Perspectives](https://bellingcat-challenges.beehiiv.com/p/shifting-perspectives) — Bellingcat Challenge Newsletter, 2025-11-03
- **Original challenge:** https://challenge.bellingcat.com/challenge/56
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

[Mohamed Magdi Abozeid](https://www.linkedin.com/in/mohamedabozeidjournalist/) turned to LinkedIn to share his approach to ‘Strait Through’. They got the name of the ship through the X account of photographer and ship tracker Yörük Işık. From the information in Yörük’s post, they knew they were looking for a ship called Irtysh sailing under the Russian flag. He found [myShipTracking](https://www.myshiptracking.com/), a website that publicly lists most ports a ship has visited in the past year. He found that Irtysh registered at only one African port called BEIRA. On[Marine Traffic,](https://www.marinetraffic.com/en/ais/home/centerx:1.9/centery:51.6/zoom:6)he found that the UN/LOCODE code for the port is: MZBEW.

Curious about MMSI and IMO numbers, or what UN/LOCODE means? If you want to learn more about important definitions in maritime research, it’s helpful to take a look at[Effenok’s first write-up](https://medium.com/@effenok/bellingcat-challege-strait-through-f6347e1fb815)of this month. She provides a lot of background information that will help you get started.

During your search, you might have noticed that the Irtysh was also the subject of one of our recent investigations. You can read that investigation here:

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
