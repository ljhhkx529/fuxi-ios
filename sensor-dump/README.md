# `sensor-dump/pack.bin` — CI fixture, not a device dump

`pack.bin` is the read-only `SSCPACK1` file pack the sensor kernel parses
(see `work/adsp-battery/ksrc/xnu/fuxi-sensors/SensorsPack.h`). The pack the
phone actually boots with is built from that device's `/vendor/etc/sensors`,
`/mnt/vendor/persist/sensors` and `/sys/devices/soc0`; it carries the phone's
own calibration and is therefore neither public nor redistributable. The
exported repository does not ship it.

`test-fuxi-sensors.py` refuses to run without a real pack (`PACK_BIN` at
`$GITHUB_WORKSPACE/sensor-dump/pack.bin` inside the kernel workflow), so the CI
build uses this fixture instead. It exercises the same parser, the same SSR
core and the same RPC calls; only the persist-side data is synthetic.

## What is real and what is not

| Entries | Source |
| --- | --- |
| 58 | Real vendor files: `TheMuppets/proprietary_vendor_xiaomi_fuxi` @ `lineage-24.0`, paths `proprietary/odm/etc/sensors/**` (56) and `proprietary/vendor/etc/sensors/**` (2), mapped to `/odm/etc/sensors/...` and `/vendor/etc/sensors/...` |
| 1 | `/.pagani/library_path` = `/odm/lib/rfsa/adsp` (the override `SensorsRpc.h` looks up) |
| 1 | `/mnt/vendor/persist/sensors/registry/registry/bmi26x_0_platform.orient` (4-byte placeholder; the test only needs the entry name) |
| 1 | `/mnt/vendor/persist/sensors/registry/sns_reg_version` = `version=14` (mirrors the device registry version string) |
| 1 | `/mnt/vendor/persist/sensors/registry/registry/ak0991x_0` (96-byte placeholder; the test renames a file over it) |
| 345 | `/mnt/vendor/persist/sensors/registry/registry/sns_reg_N.bin` placeholders, only to reach the ≥400 entries the real pack has |

407 entries, 214,801 bytes,
SHA-256 `6e2f921c4d2b6e72769d8729df8e344490fe6282baf1458531d5c37a6b0367dc`.

## Rebuilding

```bash
# staging tree mirrors the device: <root>/odm/etc/sensors/... -> /odm/etc/sensors/...
python3 work/adsp-battery/make-sensor-pack.py <staging-root> sensor-dump/pack.bin
```

The vendor half is the `sensors` subtree of that repository; the persist half is
the placeholder set described above. Do not present this file as the phone's
sensor dump; the real one belongs in the loader (`--sensor-pack`), not here.