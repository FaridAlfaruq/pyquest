/* Pure-code 8-bit Web Audio API synthesizer for PyQuest retro RPG feedback. */

const MUTE_KEY = "pyquest_sfx_muted_v1";

class RetroSfx {
  constructor() {
    this.ctx = null;
    this.muted = false;
    try {
      this.muted = localStorage.getItem(MUTE_KEY) === "true";
    } catch (_err) {
      this.muted = false;
    }
  }

  _ensureCtx() {
    if (this.muted || typeof window === "undefined") return null;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;
    if (!this.ctx) {
      this.ctx = new AudioCtx();
    }
    if (this.ctx.state === "suspended") {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }

  _tone(freqStart, freqEnd, durationSec, type = "square", gainPeak = 0.06, delaySec = 0) {
    const ctx = this._ensureCtx();
    if (!ctx) return;
    const now = ctx.currentTime + delaySec;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freqStart, now);
    if (freqEnd !== freqStart) {
      osc.frequency.exponentialRampToValueAtTime(Math.max(40, freqEnd), now + durationSec);
    }
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(gainPeak, now + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + durationSec);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + durationSec + 0.01);
  }

  isMuted() {
    return this.muted;
  }

  setMuted(flag) {
    this.muted = Boolean(flag);
    try {
      localStorage.setItem(MUTE_KEY, String(this.muted));
    } catch (_err) {
      // Ignore storage errors.
    }
  }

  playStep() {
    this._tone(130, 95, 0.035, "triangle", 0.025);
  }

  playTalk() {
    this._tone(480, 660, 0.065, "square", 0.04);
  }

  playCoin() {
    this._tone(987, 987, 0.055, "square", 0.05, 0);
    this._tone(1318, 1318, 0.11, "square", 0.05, 0.055);
  }

  playZap() {
    this._tone(320, 920, 0.12, "sawtooth", 0.045);
  }

  playPop() {
    this._tone(380, 640, 0.07, "triangle", 0.055);
  }

  playError() {
    this._tone(210, 140, 0.18, "sawtooth", 0.045);
  }

  playWarp() {
    this._tone(290, 480, 0.11, "sine", 0.045);
  }

  playFanfare() {
    this._tone(523, 523, 0.08, "square", 0.05, 0);
    this._tone(659, 659, 0.08, "square", 0.05, 0.08);
    this._tone(784, 784, 0.09, "square", 0.05, 0.16);
    this._tone(1046, 1046, 0.18, "square", 0.055, 0.25);
  }
}

export const sfx = new RetroSfx();
