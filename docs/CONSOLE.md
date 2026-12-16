# AjavLimiterMB 1.1 — visual and interaction engineering

The six original 1280 × 628 MPC touch pages use custom absolute coordinates, not the stock SDK grid. UA Topline Vocal Suite is a reference for physical depth, control finish, restrained typography and recessed displays; no commercial artwork, layout or logo is reproduced.

## Rendering
- Procedural walnut grain and satin-metal chassis with anisotropic brushed texture, edge reflections and recessed panel shadow.
- Supersampled 101-frame rotary filmstrips at 136 and 96 pixels, with knurled rim shading, reflective bevel, emissive sweep and clear pointer.
- Native parameter-bound on/off button assets including a prominent illuminated Auto Master switch.
- Distinct band colors and amber reduction indications. Spectral tiles represent measured band RMS, not an FFT curve.
- Dedicated stereo peak rails and numeric meters. Numeric filmstrips have finite display precision, while the DSP maintains floating-point measurements.
- Hand-positioned controls, focusable touchscreen components and Q-Link mappings. The SDK is used for skin serialization, preview, validation and VST2 host bindings, not audio processing.

## QA
All six default-state screenshots and four snapshots populated from measured plugin telemetry are included in [screenshots](screenshots/). The snapshots are rendered with the host skin previewer after capturing real parameter values from the native plugin test; they are not hardware photographs. Physical panel refresh rate, touch accuracy, and rendering on an actual MPC Live III remain pending.

The original generator is [tools/build_console.py](../tools/build_console.py); the reproducible pipeline is [tools/build-and-test.sh](../tools/build-and-test.sh). The custom C++ DSP is unchanged from 1.0 (apart from plugin version metadata).
