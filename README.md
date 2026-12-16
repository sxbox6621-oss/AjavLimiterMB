# AjavLimiterMB

**Original five-band mastering limiter and adaptive mastering assistant for Akai MPC Live III.**

![AjavLimiterMB measured live-DSP main preview](docs/screenshots/07-main-live-dsp-preview.png)

The design references the professional hardware-inspired aesthetics of Universal Audio's Precision mastering series and Topline Vocal Suite, but all graphics, controls, DSP and layout are original Ajav creations. No UAD artwork, algorithms, branding or code have been copied. The Akai MPC SDK is only the VST 2.4 host interface and skin/packaging toolchain; the signal path and all analysis are custom C++.

## v1.1.0 — custom mastering console

All six 1280 × 628 touch pages were redesigned using a free-positioned hardware console layout, walnut veneer, satin metal, supersampled machined rotary controls, glass instrumentation, luminous meter colors and a physical-style Auto Master switch. Each control is bound to a real parameter, and each measured display is bound to the original custom limiter DSP. No stock SDK page layout or proprietary artwork is used.

- **Main:** stereo peak rails, five-band energy, band attenuation, reconstruction peaks and master controls in a single overview.
- **Band control:** independent threshold, trim, release and audition controls in dedicated low/high views.
- **Auto:** dedicated programme adaptation controls, measured band trims and measured status.
- **Meters:** dedicated stereo measurement panel and reconstructed peak / dynamic range information.

[Visual engineering and production notes](docs/CONSOLE.md)

## Download and installation

- [Download the verified MPC installation ZIP](dist/ajavlimitermb-1.1.0-mpc.zip) · [Download audio demonstrations](dist/ajavlimitermb-1.0.0-audio-demos.zip). The 1.1.0 installation archive contains both ARM64 and ARM32 binaries. Standalone historical 1.0.0 binaries remain under `dist/binaries/`; use the 1.1.0 archive for the current console. Original source, all touch page previews and reproducible build scripts are included. [GitHub Actions](https://github.com/sxbox6621-oss/AjavLimiterMB/actions) rebuilds and validates the install archive.
- [Engineering and mathematical specification](docs/ENGINEERING.md) · [Validation reports](docs/validation/) · [Screenshots](docs/screenshots/) · [Package checksums](dist/SHA256SUMS).

Requires **MPC OS 3.10.1+** on Live III. Extract the installer ZIP; copy the whole `Ajav - VST - AjavLimiterMB` folder to the root-level `VST2 Plugins` directory on your drive. In Preferences → Enhancements (Beta), enable **Enable Enhancements** and **External Plugin Support**. Add an external effect to the master bus (or individual tracks/buses). Test in a backed-up project: the host's external plugin feature is experimental. The Live III uses ARM64; the package also includes ARM32 for supported standalone models. The MPC Sample has six hardware-mapped knobs, not a touchscreen. Desktop MPC and conventional DAW binaries are not included.

## Signal flow

Stereo input → input analysis & K weighting → five phase-aligned LR4 bands → manual gain + bounded adaptive correction → five independent linked lookahead limiters → sum → audition gain matching → stereo-linked reconstructed-peak lookahead limiter → output meters. A 384-sample delay aligns bypass (8 ms at 48 kHz).

### Flagship: Auto Master

![Auto Master measured adaptive view](docs/screenshots/08-auto-live-dsp-preview.png)

A programme-adaptive controller with three style anchors (Balanced, Trap, Dynamic). It analyses K-weighted programme energy, five-band relative RMS, stereo correlation for monitoring, input crest and gain reduction, then smoothly adjusts the amount of input drive and band trim. A deadband and correction bounds preserve intentional tonal character. Crest-sensitive drive restraint helps preserve percussion; a silence gate prevents upward gain chasing.
- **AUTO MASTER** illuminated button: enable/disable the adaptive analysis and correction.
- **Target**: K-weighted loudness objective, −20 to −8 LU.
- **Amount**: 0–100% adaptation strength.
- **Style**: Balanced, Trap, Dynamic spectral anchors.
- **Punch Guard**: restrict boost on transient-rich material.
- Live applied trim, drive, confidence and crest displayed while processing.

It is an assistant, not a universal mix repair system: it cannot recover clipped recordings, undo arrangement choices, repair stereo without user action, or infer an artist's intent. It uses deterministic, inspectable DSP, not a machine learning model.

## Controls and processing

31 editable parameters, 28 non-automatable measurement parameters, six built-in programs.

| Group | Features |
|---|---|
| Master | Input −12…+18 dB, ceiling −6…−0.1 dB, release 15…800 ms, latency-aligned bypass and drive compensation audition |
| Five bands | Sub, Low, Mid, Presence, Air; ±12 dB trim, absolute limiter threshold −24…0 dBFS, release 15…800 ms each; band solo |
| Crossovers | Four independently editable non-overlapping frequency ranges, default 120 / 500 / 2000 / 6500 Hz; complementary LR4 and allpass compensation |
| Stereo | Adjustable independent-to-linked band peak detection; fully linked final limiter |
| Output | 4x 48-tap reconstructed-peak detector, 192+192 sample lookahead, 0.60 dB internal margin, guarded sample ceiling in active mode |
| Presets | Transparent, Trap Master, Streaming Balanced, Punch Preserve, Dense Master, Clean Headroom |

### Realtime metering

Measurements come from audio processing and are published at about 30 Hz. The filmstrips display quantized values for input L/R and output L/R sample peaks, five-band input RMS, five-band attenuation, reconstructed L/R peaks, final attenuation, exponential K-weighted loudness, adaptation, crest and stereo correlation. Displays have genuine parameter bindings, not looping decorative animations. Peak and GR meters use a decaying hold.

![Live measured spectrum-band energy](docs/screenshots/10-band-energy-live-dsp-preview.png)

Screenshots marked live-DSP preview are the SDK's software render with values captured from the running VST2 plugin test. They are not photographs of hardware.

| View | Purpose |
|---|---|
| [MAIN](docs/screenshots/TUI-1-MAIN.png) | Master, channel peaks, five-band gain reduction |
| [LOW](docs/screenshots/TUI-2-LOW.png) | Sub/low/mid controls |
| [HIGH](docs/screenshots/TUI-3-HIGH.png) | Presence/air controls |
| [XOVER](docs/screenshots/TUI-4-XOVER.png) | Frequency band boundaries, measured RMS |
| [AUTO](docs/screenshots/TUI-5-AUTO.png) | Intelligent programme-adaptive control |
| [METER](docs/screenshots/TUI-6-METER.png) | Stereo and output monitoring |

## Numerical verification

| Check | Result |
|---|---|
| Official SDK host simulator | 20 passed, 0 warnings, 0 failures |
| SDK native + ARM32 + ARM64 / skin validation | Compiled, 0 errors and 0 warnings |
| K shelf at 48 kHz | Coefficients agree with BS.1770 to 1e−12 |
| LR4 crossover split at corner | −6.020600 dB per branch |
| Summed crossover magnitude | <0.00034 dB worst error on 33 tone/rate tests |
| Input/output metering | Calibrated peaks within 0.004 dB of reference sine measurements |
| Limiting | 12 stress signals, 3 sample rates; exact sample ceiling and independent 8x reconstructed peak passed |
| Auto mastering | Synthetic programme moved from −17.44 to −13.15 LU toward −12 LU |
| Supplemental invariants | 100,000 max-window comparisons; time constants, stereo linking, polarity, amount-zero identity, trim and extreme automation all passed |
| Physical hardware | Pending qualification |

This build does not claim a certified true-peak or integrated LUFS meter; see the engineering specification for the measured reconstruction tests, K-weighted averaging and limitations. Clocked oversampling is in the detector only, not an oversampled nonlinear audio path. On-device CPU, repaint/knob response, long listening sessions and codec-transcoded peak behavior have not yet been validated.

## Reproduction

```sh
python3 -m pip install numpy pillow ziglang==0.17.1
git clone https://github.com/inmusic-software/mpc-plugin-builder-sdk.git sdk
git -C sdk checkout 0e1866d2bb7d7527b4a1bde532aa754516bd0544
bash tools/build-and-test.sh
```

SDK MIT terms included in docs and the distribution. All audio examples are original synthesized test material; no samples or commercial music are distributed. Akai MPC and Universal Audio are third-party trademarks; no affiliation or endorsement is claimed.
