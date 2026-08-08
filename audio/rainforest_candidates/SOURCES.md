# Rainforest ambience candidates

These are Freesound high-quality MP3 previews for auditioning. Candidates 1-8
are CC0 field recordings; candidate 9 is CC BY 4.0. Download the lossless source
master before promoting a selected candidate into RoarPi's ambience pool.

1. `01-sri-lanka-jungle-rain.mp3`
   - Title: Light Rain - Atmosphere - Jungle Rain
   - Creator: florianreichelt
   - Source: https://freesound.org/people/florianreichelt/sounds/422052/
   - Original: 48 kHz, 16-bit stereo WAV, 8:20.843

2. `02-amazon-dusk-waterfall.mp3`
   - Title: Forest edge calm atmosphere at dusk with cricket, insect, bird,
     whistling, distant waterfall light hum recorded in Amazon rainforest
   - Creator: felix.blume
   - Source: https://freesound.org/people/felix.blume/sounds/671340/
   - Original: 48 kHz, 24-bit stereo WAV, 2:53.207

3. `03-madagascar-daytime-rainforest.mp3`
   - Title: Forest Ambience.wav
   - Creator: CHRISFOPFILMS
   - Source: https://freesound.org/people/CHRISFOPFILMS/sounds/346225/
   - Original: 48 kHz, 16-bit stereo WAV, 2:05.599

4. `04-mexico-mayan-jungle-rain.mp3`
   - Title: jungle rain 02
   - Creator: rucisko
   - Source: https://freesound.org/people/rucisko/sounds/583932/
   - Original: 44.1 kHz, 24-bit stereo WAV, 1:43.831

5. `05-mexico-howler-monkeys.mp3`
   - Title: howler_monkey_jungle_4.wav
   - Creator: itsmrjack
   - Source: https://freesound.org/people/itsmrjack/sounds/123044/
   - Original: 96 kHz, 24-bit stereo WAV, 1:08.006

6. `06-amazon-night-river-frogs.mp3`
   - Title: Forest atmosphere at night with river at 30m, cricket, frog,
     slight bird, distant toad, road hum at the end, recorded in Amazon rainforest
   - Creator: felix.blume
   - Source: https://freesound.org/people/felix.blume/sounds/670038/
   - License: CC0
   - Original: 48 kHz, 24-bit stereo WAV, 2:31.860

7. `07-colombia-choco-night.mp3`
   - Title: Jungle_Choco 01.wav
   - Creator: jaime_enrique
   - Source: https://freesound.org/people/jaime_enrique/sounds/424763/
   - License: CC0
   - Original: 44.1 kHz, 16-bit stereo WAV, 1:00.446

8. `08-amazon-cacique-birds.mp3`
   - Title: Yellow-rumped Cacique Birds in the Amazonian Rainforest
   - Creator: felix.blume
   - Source: https://freesound.org/people/felix.blume/sounds/408651/
   - License: CC0
   - Original: 96 kHz, 24-bit stereo WAV, 4:25.928

9. `09-costa-rica-canopy.mp3`
   - Title: Costa Rica Rainforest
   - Creator: RTB45
   - Source: https://freesound.org/people/RTB45/sounds/459925/
   - License: CC BY 4.0
   - Original: 44.1 kHz, 16-bit stereo WAV, 5:38.175

## Playback requirement

Each MQTT ambience `ON` command selects one recording and loops that same
recording until `OFF`. A later `ON` command selects again and restarts playback
from the beginning.
