from ....controller.actions import Action
from .. import FractalIICallback, FractalIIMappings, FractalIILabel, COLOR_UTILITY

# Utility: Tap Tempo. Taps with the tap tempo CC of the device (I/O > CTRL > Tap Tempo, default CC 14). The LED toggles between
# bright and dim on every beat (requires DIN MIDI and I/O > MIDI > SEND REALTIME SYSEX = TEMPO or ALL on the device).
def TAP_TEMPO(label = FractalIILabel.FUNCTION,    # Label: FUNCTION ("Tap Tempo") or BPM (see FractalIILabel)
              cc = 14,                            # Tap tempo CC as set on the device (I/O > CTRL > Tap Tempo)
              midi_channel = 1,                   # MIDI channel of the device in range [1..16] (I/O > MIDI > Channel)
              display = None,
              id = False,
              use_leds = True,
              enable_callback = None,
              color = None,                       # Color override (default: utility category color)
              text = None                         # Custom label text
    ):
    return Action({
        "callback": _FractalIITapTempoCallback(
            label = label,
            cc = cc,
            channel = midi_channel - 1,
            color = color if color else COLOR_UTILITY,
            text = text
        ),
        "display": display,
        "id": id,
        "useSwitchLeds": use_leds,
        "enableCallback": enable_callback
    })


class _FractalIITapTempoCallback(FractalIICallback):
    def __init__(self, label, cc, channel, color, text):
        self.__mapping_beat = FractalIIMappings.TEMPO_BEAT()
        mappings = [self.__mapping_beat]

        self.__mapping_bpm = None
        if label == FractalIILabel.BPM:
            self.__mapping_bpm = FractalIIMappings.TEMPO_BPM()
            mappings.append(self.__mapping_bpm)

        super().__init__(
            color = color,
            text = text,
            mappings = mappings
        )

        self.__mapping_tap = FractalIIMappings.TAP_TEMPO(cc, channel)
        self.__bright = False
        self.__last_beat = None

    def push(self):
        self._appl.client.set(self.__mapping_tap, 127)

    def update_displays(self):
        # The device only sends a pulse on every beat, so the LED toggles on every beat. A timed flash cannot be used:
        # update() is only called every update interval, so the flash would end up to one interval too late.
        beat = self.__mapping_beat.value
        if beat != None and beat != self.__last_beat:
            self.__last_beat = beat
            self.__bright = not self.__bright

        if self.__mapping_bpm:
            text = f"{ self.__mapping_bpm.value } bpm" if self.__mapping_bpm.value != None else ""
        else:
            text = "Tap Tempo"

        self._show(self.BRIGHT if self.__bright else self.DIM, self._color, text)
