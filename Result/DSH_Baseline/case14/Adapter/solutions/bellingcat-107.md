# Bellingcat Challenge #107 — Internal Displacement

- **Answer:** `04/11/2012`
- **Series:** Orbital Viewpoints
- **Source:** [Data Digging: 111 - 114](https://bellingcat-challenges.beehiiv.com/p/data-digging-111-114) — Bellingcat Challenge Newsletter, 2026-10-05
- **Original challenge:** https://challenge.bellingcat.com/challenge/107
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

Let’s see how you found the answers!

For ‘Shifting Sands’, [Alp](https://substack.com/@alpakciger) explained that they found their first clue in the challenge description. ‘Ancient and modern mega-projects’ suggested that the photo might have been taken in Egypt. A search for mega-projects constructed after 2013 quickly pointed them to The Octagon, the Ministry of Defense complex in Egypt’s New Administrative Capital, as a candidate. Its location is easily found on Google Earth, which also provides historic satellite imagery. Going back through historical imagery confirmed that the location showed the same barren desert as shown in the challenge photo before construction began.

[Alp](https://substack.com/@alpakciger) also solved ‘Internal Displacement’ by determining the location of the image. The challenge description led them to search for refugee camps along the Syrian-Turkish border. They looked at patterns in parcel boundaries, agricultural textures and road networks on satellite imagery to determine that the photo was taken on the Syrian side of the border. Using the olive groves, roads and the original village, they found features that matched the Syrian town of Āţimah. Again, they used the historical imagery feature on Google Earth to determine when the encampment first appeared on satellite imagery.

‘Polderdash’ was solved by Yuki Okuda on their blog, [yag.xyz](http://yag.xyz/). The title of this challenge provided a good hint that was especially easy to spot for Dutch speakers. Yuki used the term ‘polder’ in a Google search which pointed them to the Netherlands as a potential location. They eventually found a location with matching features on Google Maps, and then turned to the data layers feature in Google Earth. Adding the data layer for postcodes showed the same polygons as in the challenge image, which allowed them to find the postal code for the highlighted area.

For ‘Mapped Out’ we turned to [Squirrelfinder General](https://medium.com/@squirrelfindergeneral?source=post_page---byline--deb61e6ec243-----------------------------------------) on Medium. The challenge description hinted to recent reports about the Trump administration requesting commercial satellite providers delay or downgrade visuals across the Middle East. This, combined with the runway code that’s visible in the challenge image, led them to the conclusion that it was a military base somewhere in the Middle East. But cross-referencing using Google Maps proved difficult, as the imagery of all US bases was heavily downgraded.

_Blurry imagery on Google Maps_

Still, the general shapes match the Ali Al Salem Airbase in Kuwait. The second part of the challenge proved trickier, but luckily there was a useful tip in the Discord [chat](https://discord.com/channels/709752884257882135/1546464119778058350): “You need to find a way to read the numbers marked on the ground.” Because the imagery on Google is blurred, they needed a different satellite imagery provider to read the numbers. Yandex, a Russian provider, will certainly have unblurred photos of the base, but somehow so does the search engine Bing! This is where they found the solution to the challenge.

‘Shadow Play’ was an introduction to the interpretation of [Synthetic Aperture Radar](https://www.earthdata.nasa.gov/learn/earth-observation-data-basics/sar)(SAR) imagery for many of you, including [Edwin Rietberg](https://www.edwinrietberg.nl/blog/2026/09/09/400/). Something that’s important to know about [SAR](https://www.earthdata.nasa.gov/learn/earth-observation-data-basics/sar) imagery is that it sends radio pulses towards the Earth’s surface and captures the reflected signals. The large black section in the challenge image indicates terrain that blocks the radar signal. The size of this dark area suggests that the city in the image might have very steep terrain, like cliffs.

_The steep cliffs in Ronda, Spain. Image source: Reuters_

Edwin looked at the image metadata, which included the filename with information about the satellite that took the image and the capture time. On this [website](https://www.space-track.org/basicspacedata/query/class/gp_history/NORAD_CAT_ID/58297/EPOCH/2026-08-25--2026-09-05/orderby/EPOCH)[(login required)](https://www.space-track.org/basicspacedata/query/class/gp_history/NORAD_CAT_ID/58297/EPOCH/2026-08-25--2026-09-05/orderby/EPOCH), you can find orbital information that can be used to calculate the satellite's position for a certain date and time. This narrowed down the search to Spain. A Google search for towns with steep cliffs revealed that Ronda was a match.

Want to learn more about using SAR imagery in open source investigations?

Check out this guide:

That’s it for this month’s Bellingcat Challenge Newsletter. We’d love to hear your feedback on the challenges. You can also join us on [Discord](http://discord.com/invite/bellingcat) and let us know if you have ideas for future challenges.

If someone forwarded you this newsletter and you’d like to subscribe, click [here](https://bellingcat-challenges.beehiiv.com/subscribe).

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
