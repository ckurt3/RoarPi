# Audio assets

The initial deployment uses the public-domain forest ambience recording
[`20090610 0 ambience.ogg`](https://commons.wikimedia.org/wiki/File:20090610_0_ambience.ogg)
from Wikimedia Commons as `audio/jungle.ogg`.

The dinosaur effect uses excerpt D, from 36.0 seconds through the end of the
CC0 recording [`T-Rex Calls`](https://freesound.org/people/CaveboyTup/sounds/529462/)
by CaveboyTup, as `audio/dinosaur-roar.wav`. The recording combines alligator,
lion, and elk samples into a T-Rex growl, bellow, and roar. The excerpt is
attenuated and faded at both ends so it blends into the jungle ambience. The
future toilet-lid sensor will publish a one-shot MQTT command to play it.

For the smoothest loop, trim silence from both ends of the ambience and use a
crossfaded or naturally repeating recording.
