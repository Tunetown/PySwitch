from ....controller.actions import Action
from .. import FractalCallback, FractalLabel, COLOR_UTILITY
from ..mappings.tempo import MAPPING_TAP_TEMPO, MAPPING_TEMPO_BEAT, MAPPING_TEMPO_BPM

# Utility: Tap Tempo. The LED toggles between bright and dim on every beat (requires DIN MIDI and Send Realtime
# Sysex = ON on the device).
def TAP_TEMPO(label = FractalLabel.FUNCTION,      # Label: FUNCTION ("Tap Tempo") or BPM (see FractalLabel)
              display = None,
              id = False,
              use_leds = True,
              enable_callback = None,
              color = None,                       # Color override (default: utility category color)
              text = None                         # Custom label text
    ):
    return Action({
        "callback": _FractalTapTempoCallback(
            label = label,
            color = color if color else COLOR_UTILITY,
            text = text
        ),
        "display": display,
        "id": id,
        "useSwitchLeds": use_leds,
        "enableCallback": enable_callback
    })


class _FractalTapTempoCallback(FractalCallback):
    def __init__(self, label, color, text):
        self.__mapping_beat = MAPPING_TEMPO_BEAT()
        mappings = [self.__mapping_beat]

        self.__mapping_bpm = None
        if label == FractalLabel.BPM:
            self.__mapping_bpm = MAPPING_TEMPO_BPM()
            mappings.append(self.__mapping_bpm)

        super().__init__(
            color = color,
            text = text,
            mappings = mappings
        )

        self.__bright = False
        self.__last_beat = None

    def push(self):
        self._appl.client.set(MAPPING_TAP_TEMPO(), 0)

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
