/**
 * Tests for the Fractal tuner (state derived from the tuner push data)
 */
class FractalTunerTests extends FractalTestBase {

    /**
     * Tuner switched on/off on the device
     */
    async testTriggeredFromClient() {
        await this.loadPreset(0);
        expect(await this.tunerShown()).toBe(false);

        this.client.tuner.setEnabled(true);
        await this.ticks();
        expect(await this.tunerShown()).toBe(true);

        // Note name (the device sends the note with 0 = A)
        this.client.tuner.setNote(4);
        await this.ticks();
        expect(await this.tunerNote()).toBe("E");

        this.client.tuner.setNote(9);
        await this.ticks();
        expect(await this.tunerNote()).toBe("A");

        // Push data stops: tuner display ends after the timeout (1.5 s)
        this.client.tuner.setEnabled(false);
        await this.ticks(25);
        expect(await this.tunerShown()).toBe(false);
    }

    /**
     * Tuner switched on by a switch (pressed or held), switched off by releasing any switch
     */
    async testFromSwitch(name, hold, offSwitchName) {
        await this.loadPreset(0);

        hold ? await this.hold(name) : await this.press(name);
        expect(this.client.tuner.enabled).toBe(true);
        expect(await this.tunerShown()).toBe(true);

        await this.press(offSwitchName);
        expect(this.client.tuner.enabled).toBe(false);
        expect(await this.tunerShown()).toBe(false);
    }

    /**
     * Returns the note name shown on the tuner display
     */
    async tunerNote() {
        return await this.python(`
            runner.controller.ui._UiController__current_splash_element.label_note.text
        `);
    }
}
