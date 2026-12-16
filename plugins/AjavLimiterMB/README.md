# AjavLimiterMB 1.1.0 — stereo mastering effect for MPC

Five-band custom-DSP limiter and adaptive mastering assistant with 31 editable parameters, 28 measured telemetry parameters, six factory programs and six touchscreen views. No Akai audio DSP is used. The official MPC SDK supplies only the plugin ABI, host parameter bindings, skin serialization and packaging. All six touch pages use original pixel-positioned console artwork, machined control filmstrips and real parameter bindings.

## Install
MPC OS 3.10.1 or later. Unzip, then copy the whole `Ajav - VST - AjavLimiterMB` folder into `VST2 Plugins` at the root of a drive. Enable both **Enable Enhancements** and **External Plugin Support** in Preferences → Enhancements (Beta). Open an insert on the master bus and choose External Plugins → AjavLimiterMB. Begin with Transparent and enable Auto Master when desired.

For MPC Sample (firmware v1.4.0+), this is an effect with six mapped hardware controls; no touchscreen views. Enable Custom Plug-In Support under MIDI Config → Dev Enhancements (Beta), copy the folder to `VST2 Plugins` on its microSD card.

**Development build:** SDK host simulator and scientific DSP tests passed, not yet run on a physical MPC. External plugin support is experimental; test in a backed-up project. The displayed K-weighted loudness and reconstructed peak are estimates, not a certified broadcast/true-peak meter. Bypass intentionally passes the latency-aligned original un-limited signal. Avoid bypass at excessive monitoring levels.

Source, full engineering note, audio examples and validation: https://github.com/sxbox6621-oss/AjavLimiterMB
