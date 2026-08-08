# Audio assets

The initial deployment uses the public-domain forest ambience recording
[`20090610 0 ambience.ogg`](https://commons.wikimedia.org/wiki/File:20090610_0_ambience.ogg)
from Wikimedia Commons as `audio/jungle.ogg`.

The ambience pool also includes four rainforest field recordings:

- `ambiences/sri-lanka-jungle-rain.wav`, the 48 kHz/16-bit stereo master of
  [`Light Rain - Atmosphere - Jungle Rain`](https://freesound.org/people/florianreichelt/sounds/422052/)
  by florianreichelt.
- `ambiences/amazon-dusk-waterfall.wav`, the 48 kHz/24-bit stereo master of
  [`Forest edge calm atmosphere at dusk`](https://freesound.org/people/felix.blume/sounds/671340/)
  by felix.blume.
- `ambiences/amazon-night-river-frogs.wav`, the 48 kHz/24-bit stereo CC0 master
  of [`Forest atmosphere at night with river`](https://freesound.org/people/felix.blume/sounds/670038/)
  by felix.blume.
- `ambiences/costa-rica-canopy.wav`, the 44.1 kHz/16-bit stereo master of
  [`Costa Rica Rainforest`](https://freesound.org/people/RTB45/sounds/459925/)
  by RTB45, licensed CC BY 4.0.

Each MQTT ambience `ON` or `PLAY` command selects one pool entry and loops that
same recording until `OFF`. Node-RED emits `ON` only when occupancy changes to
occupied, so the recording stays fixed until the visit ends.

Each toilet-lid trigger chooses from the current jungle's dynamically shuffled
roar pool. Every jungle has an independent shuffle containing every configured
roar, so all combinations play before that jungle repeats a roar:

- `roars/cgeffex-trex-roar.wav`, the 48 kHz/16-bit stereo master of
  [`Trex roar.wav`](https://freesound.org/people/CGEffex/sounds/96223/) by
  CGEffex, licensed CC BY 4.0.
- `roars/jarredgibb-dinosaur-5.wav`, the 96 kHz/24-bit stereo master of
  [`Dinosaur 5.wav`](https://freesound.org/people/JarredGibb/sounds/233284/) by
  JarredGibb, licensed CC0.
- `roars/caveboytup-trex-roar.wav`, excerpt D from 36.0 seconds through the end
  of [`T-Rex Calls`](https://freesound.org/people/CaveboyTup/sounds/529462/) by
  CaveboyTup, licensed CC0. It is attenuated and faded at both ends so it blends
  into the jungle ambience.

For the smoothest loop, trim silence from both ends of the ambience and use a
crossfaded or naturally repeating recording.
