# Bellingcat Challenge #83 — Synthetic Signals

- **Answer:** `caravan routes in 1973 Germany and Brazil`
- **Series:** Acoustic Adventures
- **Source:** [Above and Beyond](https://bellingcat-challenges.beehiiv.com/p/above-and-beyond) — Bellingcat Challenge Newsletter, 2026-05-04
- **Original challenge:** https://challenge.bellingcat.com/challenge/83
- **Verification:** official newsletter answer; confirmed against the challenge's client-side `answer_check` ciphertext (known-plaintext AES oracle).

## Solution Summary

The first challenge featured the soundscape of a city. Writing on their blog, [Field Notes](https://nezrkaan.com/writeups/urban-symphony), Nezr Kaan began by identifying acoustic details that could point to a specific city. They heard church chimes, bicycle sounds and public service announcements at a station. The announcements are in English, but it doesn’t sound like a native English accent. Searching for the exact phrase that can be heard in the announcement led to a Reddit thread about Amsterdam. This was enough for Nezr to start the search for the churches and bell towers in this city. On [towerbells.org](https://towerbells.org/), a database of bell towers worldwide, they compared the tempo, the interval pattern as well as the the weight and timbre of each set of bells. One recording of the Munttoren, a tower located in central Amsterdam, perfectly matched the audio in the challenge.

To start solving ‘A Very Cold Case’ you needed to identify the national anthems heard within the clip. [Marco Dalla Stella](https://medium.com/@md3934/acoustic-adventures-1-and-2-writeup-9d81fcbf4221) recognised those of the USSR/Russia and Germany. But to identify the third he had to go through a list of prize winning countries at the Winter Olympics. He found the anthem matched that of Czechoslovakia. All three countries underwent major changes in the late 20th century. But the audio clip would have had to have been played before the the dissolution of Czechoslovakia.. Marco looked at the results of Czechoslovakia at the different Olympic Games until he found a podium shared by the USSR, West Germany and Czechoslovakia at the 1976 Winter Olympics in Innsbruck.

‘Synthetic Signals’ was a crash course in identifying deepfake audio for many of you! In the voice recording, there were a few words replaced with deepfake audio - but how to determine which ones? In audio editing software like [Audacity](https://www.audacityteam.org/), it is possible to generate a spectrogram of the audio fragment. Audio deepfakes are often distinguishable from real human speech by analyzing specific frequency inconsistencies. In the spectrogram below you can see that there are some words where the high frequencies tail off faster. In this case, the absence of higher frequencies helps identify the words in the text that were generated using AI.

Spectogram made in Audacity

In their [Field Notes](https://nezrkaan.com/writeups/rapid-fire) blog, Nezr Kaan explains how they tackled ‘Rapid Fire’. The challenge description discussed unrest in South Sudan, which led Nezr to interpret the audio recording as containing gunshots or combat sounds. However, an animal sound in the background challenged that assumption. Simply googling “South Sudan animal sounds like gunshot” proved sufficient. Recordings of the shoebill, a bird native to South Sudan, matched the sound heard in the challenge audio.

For the last challenge ‘Trace the Call’, the clue lies in the keypad tones. Each number on a keypad produces a unique sound created by combining two specific frequencies, making it possible to distinguish between them using a DTMF [decoder](https://dtmf.netlify.app/). The ringing tone that can be heard also helps to identify the country that the call is being made this [Wikipedia](https://en.wikipedia.org/wiki/Ringing_tone) article helpfully shares some examples of ringing tones that can be heard in different parts of the world. A Bellingcat Discord member ended up finding the phone number derived from the keypad tones in a press release, linking it to the office of former Singapore prime minister Goh Chok Tong.

That’s it for this month’s Bellingcat Challenge Newsletter. We’d love to hear your feedback on the challenges. You can also join us on [Discord](http://discord.com/invite/bellingcat) and let us know if you have ideas for future challenges.

If someone forwarded this newsletter to you and you’d like to subscribe, you can do that [here](https://bellingcat-challenges.beehiiv.com/subscribe).

---

*Reference summary extracted from the official Bellingcat Challenge Newsletter "Your Approaches" section. Newsletter screenshots are omitted; external links are kept with tracking parameters removed.*
