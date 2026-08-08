# RoarPi audio catalog

This catalog records what every rainforest ambience and dinosaur-roar asset is,
where it came from, and whether RoarPi currently plays it. The authoritative
license notices for bundled runtime assets remain in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Runtime behavior

- `ROARPI_AMBIENT_FILES` is the five-track **live ambience rotation**. Each
  MQTT `ON` or `PLAY` chooses one shuffled recording and loops that same file
  until `OFF` or another `ON`/`PLAY` command. Node-RED emits `ON` only on the
  transition to occupied, keeping the selected recording fixed for the visit.
- `ROARPI_ROAR_FILES` is the **live roar rotation**. Each jungle dynamically
  gets its own shuffled bag of every configured roar, and each toilet-open
  trigger draws and plays the next roar from the current jungle's bag. Every
  configured roar plays with a jungle before that jungle repeats a roar.
- Candidate MP3s are auditioning previews only. RoarPi uses lossless source
  masters whenever a candidate is promoted to a live rotation.

## Live rainforest rotation

| File | What it is | Source and creator | License | Runtime master |
| --- | --- | --- | --- | --- |
| `audio/jungle.ogg` | General forest ambience | [20090610 0 ambience.ogg](https://commons.wikimedia.org/wiki/File:20090610_0_ambience.ogg) by nille | Public domain | Stereo Ogg Vorbis, 44.1 kHz, 2:03.43 |
| `audio/ambiences/sri-lanka-jungle-rain.wav` | Light rain in a Sri Lankan jungle | [Light Rain - Atmosphere - Jungle Rain](https://freesound.org/people/florianreichelt/sounds/422052/) by florianreichelt | CC0 1.0 | Stereo WAV, 48 kHz/16-bit, 8:20.84 |
| `audio/ambiences/amazon-dusk-waterfall.wav` | Amazon rainforest at dusk with crickets, insects, birds, whistling, and a distant waterfall | [Forest edge calm atmosphere at dusk](https://freesound.org/people/felix.blume/sounds/671340/) by felix.blume | CC0 1.0 | Stereo WAV, 48 kHz/24-bit, 2:53.21 |
| `audio/ambiences/amazon-night-river-frogs.wav` | Amazon rainforest at night with a nearby river, crickets, frogs, a bird, a distant toad, and faint road hum near the end | [Forest atmosphere at night with river](https://freesound.org/people/felix.blume/sounds/670038/) by felix.blume | CC0 1.0 | Stereo WAV, 48 kHz/24-bit, 2:31.86 |
| `audio/ambiences/costa-rica-canopy.wav` | Costa Rican rainforest canopy ambience | [Costa Rica Rainforest](https://freesound.org/people/RTB45/sounds/459925/) by RTB45 | CC BY 4.0 | Stereo WAV, 44.1 kHz/16-bit, 5:38.18 |

## Live dinosaur-roar rotation

| File | What it is | Source and creator | License | Runtime master |
| --- | --- | --- | --- | --- |
| `audio/roars/cgeffex-trex-roar.wav` | A recreation of the original *Jurassic Park* T-Rex roar | [Trex roar.wav](https://freesound.org/people/CGEffex/sounds/96223/) by CGEffex | CC BY 4.0 | Stereo WAV, 48 kHz/16-bit, 4.70s |
| `audio/roars/jarredgibb-dinosaur-5.wav` | A short layered dinosaur roar/growl | [Dinosaur 5.wav](https://freesound.org/people/JarredGibb/sounds/233284/) by JarredGibb | CC0 1.0 | Stereo WAV, 96 kHz/24-bit, 2.13s |
| `audio/roars/caveboytup-trex-roar.wav` | Excerpt D from 36 seconds through the end, attenuated and faded to blend with the jungle | [T-Rex Calls](https://freesound.org/people/CaveboyTup/sounds/529462/) by CaveboyTup | CC0 1.0 | Stereo WAV, 44.1 kHz/16-bit, 10.22s |

`audio/dinosaur-roar.wav` is a byte-identical compatibility copy of
`audio/roars/caveboytup-trex-roar.wav`. It is only the fallback used when no
multi-file roar rotation is configured.

## Rainforest auditioning previews

| Preview | What it is | Source and creator | License | Status |
| --- | --- | --- | --- | --- |
| `01-sri-lanka-jungle-rain.mp3` | Light rain in a Sri Lankan jungle | [Light Rain - Atmosphere - Jungle Rain](https://freesound.org/people/florianreichelt/sounds/422052/) by florianreichelt | CC0 1.0 | Promoted to live lossless master |
| `02-amazon-dusk-waterfall.mp3` | Amazon rainforest at dusk with insects, birds, and a distant waterfall | [Forest edge calm atmosphere at dusk](https://freesound.org/people/felix.blume/sounds/671340/) by felix.blume | CC0 1.0 | Promoted to live lossless master |
| `03-madagascar-daytime-rainforest.mp3` | Daytime rainforest ambience from Madagascar | [Forest Ambience.wav](https://freesound.org/people/CHRISFOPFILMS/sounds/346225/) by CHRISFOPFILMS | CC0 1.0 | Audition only |
| `04-mexico-mayan-jungle-rain.mp3` | Rain in the Mayan jungle in Mexico | [jungle rain 02](https://freesound.org/people/rucisko/sounds/583932/) by rucisko | CC0 1.0 | Audition only |
| `05-mexico-howler-monkeys.mp3` | Jungle ambience with howler monkeys in Mexico | [howler_monkey_jungle_4.wav](https://freesound.org/people/itsmrjack/sounds/123044/) by itsmrjack | CC0 1.0 | Audition only |
| `06-amazon-night-river-frogs.mp3` | Amazon rainforest at night with river, crickets, frogs, bird, and distant toad | [Forest atmosphere at night with river](https://freesound.org/people/felix.blume/sounds/670038/) by felix.blume | CC0 1.0 | Promoted to live lossless master |
| `07-colombia-choco-night.mp3` | Night ambience from the Choco jungle in Colombia | [Jungle_Choco 01.wav](https://freesound.org/people/jaime_enrique/sounds/424763/) by jaime_enrique | CC0 1.0 | Audition only |
| `08-amazon-cacique-birds.mp3` | Yellow-rumped cacique birds in the Amazon rainforest | [Yellow-rumped Cacique Birds in the Amazonian Rainforest](https://freesound.org/people/felix.blume/sounds/408651/) by felix.blume | CC0 1.0 | Audition only |
| `09-costa-rica-canopy.mp3` | Costa Rican rainforest canopy ambience | [Costa Rica Rainforest](https://freesound.org/people/RTB45/sounds/459925/) by RTB45 | CC BY 4.0 | Promoted to live lossless master |

These previews live in `audio/rainforest_candidates/`.

## Dinosaur-roar auditioning previews

| Preview | What it is | Source and creator | License | Status |
| --- | --- | --- | --- | --- |
| `01-dino-growl-alessandrobraz.mp3` | Short dinosaur growl | [Dino Growl](https://freesound.org/people/Alessandrobraz/sounds/727775/) by Alessandrobraz | CC0 1.0 | Audition only |
| `02-dinosaur-growl-123agumon.mp3` | Short dinosaur growl | [Dinosaur Growl](https://freesound.org/people/123agumon/sounds/147527/) by 123agumon | CC0 1.0 | Audition only |
| `03-dinosaur-5-jarredgibb.mp3` | Short layered dinosaur roar/growl | [Dinosaur 5](https://freesound.org/people/JarredGibb/sounds/233284/) by JarredGibb | CC0 1.0 | Promoted to live lossless master |
| `04-roars-growls-gojisos-full.mp3` | Two-minute collection of dinosaur roars and growls | [Dinosaur Roars and Growls](https://freesound.org/people/GojiS.O.S./sounds/412940/) by GojiS.O.S. | CC0 1.0 | Audition only |
| `05-roars-growls-v2-gojisos-full.mp3` | Extended collection of dinosaur roars and growls | [Dinosaur Roars and Growls V2](https://freesound.org/people/GojiS.O.S./sounds/641743/) by GojiS.O.S. | CC0 1.0 | Audition only |
| `01-king-of-the-forest-nerdwizard78.mp3` | Short T-Rex roar | [T-rex roar -KingofTheForest.wav](https://freesound.org/people/Nerdwizard78/sounds/643747/) by Nerdwizard78 | CC0 1.0 | Audition only |
| `02-jurassic-park-recreation-cgeffex.mp3` | Recreation of the original *Jurassic Park* T-Rex roar | [Trex roar.wav](https://freesound.org/people/CGEffex/sounds/96223/) by CGEffex | CC BY 4.0 | Promoted to live lossless master |
| `03-tyrannosaurus-roar-bolkmar.mp3` | T-Rex roar | [Tyrannosaurus Rex - Roar](https://freesound.org/people/bolkmar/sounds/607939/) by bolkmar | CC BY 4.0 | Audition only |
| `04-tyrannosaurus-calling-bolkmar.mp3` | Longer T-Rex calling roar | [Tyrannosaurus Rex - Calling roar](https://freesound.org/people/bolkmar/sounds/607936/) by bolkmar | CC BY 4.0 | Audition only |
| `05-tyrannosaurus-fight-bolkmar.mp3` | T-Rex fight roar | [Tyrannosaurus Rex - Fight roar 01](https://freesound.org/people/bolkmar/sounds/607935/) by bolkmar | CC BY 4.0 | Audition only |

The first five previews live in `audio/candidates/`; the T-Rex-specific set
lives in `audio/trex_candidates/`.

## License references

- [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)
- [CC BY 4.0 International](https://creativecommons.org/licenses/by/4.0/)
