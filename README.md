**English** · [Русский](README.ru.md) · [Italiano](README.it.md)

# Clean Android 12 for the T95 (Allwinner H616)

Android 12 (TV) for the T95 H616 TV box. I built it from the official
Orange Pi Zero 3 sources (`H618-Android12-Src`, Allwinner BSP) and ported it to the T95. Since b18 the kernel
is updated from 5.4.125 to **5.4.302**.
It has no bloatware and no malware, and it includes AOSP security patches.

This repository contains **the patches and tools** needed to rebuild the firmware from the sources.
The ready-to-flash image is in [Releases](../../releases).

## Why

The stock T95 firmware is infected: preinstalled software installs apps by itself and talks to remote
servers. Instead of cleaning it, I rebuilt Android 12 from scratch, starting from published sources.

## What's inside

- Android 12 (TV), 64-bit, **user / release-keys** build
- SELinux **enforcing** (stock firmware and the Allwinner SDK use permissive)
- AOSP security patches **android-security-12.0.0_r34 → r69** (January 2025) on 27 projects (Bluetooth,
  frameworks/av, frameworks/base, webp, freetype, libxml2, skia, …). Security patch level **2025-01-01**.
  This covers the framework. Since b18 the kernel is **5.4.302** (LTS fixes up to December 2025, the last 5.4
  release); the closed-source Allwinner vendor blobs (GPU, video, Wi-Fi) cannot be updated.
- All system apps and secure boot (toc0/toc1/vbmeta) are signed with **my own keys**, not with the public
  Allwinner SDK keys that anyone can use
- **Arc Launcher** 1.3.0 (since u7b; 1.2.0 in b25; 1.0.10 from b21 to b24; a GPL fork of LTvLauncher/FLauncher), rebuilt without the self-updater and
  with a dark default background. It uses 0% CPU when idle and keeps the remote focus when a Bluetooth mouse connects
  during boot. Since b23 the home screen opens with *All Apps* already visible (no default Favorites dock, which
  pushed the apps below the screen) and the focus frame is always drawn (with some mice connected, e.g. a Logitech
  M590, it disappeared and the remote seemed dead). 1.2.0 adds Watch Next and Unsplash/Reddit wallpapers. Up to b19 the launcher was **FLauncher** (osrosal fork 2025.07.001) with the card highlight animation
  off by default (with it on, it redraws at 60 fps and keeps one core at ~95%). Arc is in English only for now.
- Apps: **F-Droid**, **SmartTube**, **VLC**, **Material Files**, **Downloader** (AFTVnews) and
  **Cromite 153** as WebView (replacing the old AOSP WebView 91). In u7b also **Aurora Store**, **Obtainium** and
  **LocalSend**
- Since b19: the system file/folder picker (**DocumentsUI**), needed by backup apps such as Alpha Backup and to
  add an SD card in Material Files; apps can read the CPU temperature; the boot sound is 24 dB quieter
- Since b21: window/transition animations at 0.5x by default (at 1x the Mali/HWC shows torn frames when apps
  open/close), a dark neutral system wallpaper instead of the Orange Pi logo, **VLC from F-Droid** (it now updates
  from F-Droid), and Bluetooth LE privacy only on controllers that support it (BLE mice/remotes reconnect after a
  reboot on BT 4.0 chips)
- Since b23: **apps installed by the user can start at boot** (temperature overlays, weather widgets, "start on
  boot" options). Allwinner's background manager (Awbms, `awbms_config`) blocked `BOOT_COMPLETED` and background
  services for every app not on its whitelist. The build is now split by board: the image names, the Android
  product and the device name say which board they are for (see [Flashing](#flashing))
- Since b25: one image for both Wi-Fi variants of the H616-T95MAX-V4.0 (UWE5622 and XR819): the kernel sets the
  voltage mode of the Wi-Fi pin bank PG from the voltage detected by the SoC (kernel `0006`). The *System sounds*
  switch is back in *Settings → Device Preferences → Display & Sound* (Allwinner had removed it) and click sounds are
  off by default. The default screensaver is the Arc Launcher clock (before, it was a screensaver missing from the
  firmware). The front display shows `boot` instead of `bOOt`
- IR remote (it also wakes the box from sleep), FD655 front display (clock and LAN/Wi-Fi/USB icons),
  device name `T95_h616`
- **Power off from the remote**: a long press on power opens a *Power off / Restart* menu, which you can
  navigate with the remote's arrow keys. *Power off* turns off HDMI and the front display and waits; press
  power on the remote to turn the box back on. With the plain Allwinner code the T95 rebooted instead of
  powering off; b13–b15 worked around it in BL31, b16 fixes the real cause (see [Power off](#power-off)).
- The RTC keeps the time and the reboot flags across a reboot (before b16 every reset cleared it).

No Google services (GApps). To install apps, use F-Droid, Aurora Store (preinstalled in u7b) or Downloader.

### Removed

- Allwinner security holes: **unauthenticated root ADB over the network** (port 5555 open to the whole LAN),
  `runin.sh` (ran commands from a file on `/sdcard` as root), `preinstall` / `preloaddata` (silent APK
  install at boot), `appsdisable`, `fix_traceing`, and `platform_app` with `mlstrustedsubject`
- Since u7b: **`qw`**, a renamed `su` daemon from the Allwinner SDK that runs as root. I had missed it: **all the images
  before u7b contain it**. The SELinux policy lets only system and platform apps reach it (read from the policy, not tested),
  so normal apps should be blocked, but a flaw in a system app could be turned into root. Reported in
  [issue #5](../../issues/5). `tools/check_backdoors.py` now stops my build if a known component of this kind comes back
- 26 apps: Allwinner factory tests and demos (Test_AD, which changes the boot logo and animation;
  DragonBox, DragonAgingTV, DragonAtt, AwlogSettings, TvdFileManager, VideoPlayer, Update) and apps that
  are useless on a TV (EasterEgg, Traceur, LiveTv, DeskClock, PhotoTable, WebScreensaver, Contacts,
  Calendar, Camera2, Music, SoundRecorder, ExactCalculator, QuickSearchBox, SimAppDialog,
  WAPPushManager, NfcNci, SecureElement)

## Tested hardware

T95, board **H616-T95MAX-V4.0**, Allwinner H616, 4 GB RAM (8 × Samsung K4B4G0446B), PMIC **AXP806** (on my
board the chip is marked **AXP305**: same chip ID 0x60 and registers, handled as AXP806), Wi-Fi/BT **UWE5622**
(module marked **AW859A**), FD6551 display controller,
Ethernet AC200 (100 Mbit).

**Works:** boot, HDMI 1080p, Ethernet, Wi-Fi 2.4/5 GHz, Bluetooth (A2DP speaker), hardware video
decoding (SmartTube VP9, VLC H.264 4K), Mali-G31 GPU, IR remote, sleep/wake and power off/on from the
remote, FD655 display, both USB ports.
**Not tested:** HDMI audio, CEC.

A second board, **H616-T95MAX-AXP313A-V2.0** (PMIC **AXP313A**, Wi-Fi/BT **BCM43342**, 2 GB), has its own board
folder `configs/t95-axp313`, its own product `apollo_t95axp313` and its own **release** (`axp313-b25-final`, before:
`axp313-final` and the test pre-releases `axp313-*`), tested by a 4PDA user on the **eMMC** version. Since axp313-test11 sleep and wake-up work there too: the Wi-Fi host-wake
interrupt blocked light sleep (s2idle), so it is no longer a wakeup source (kernel `0005`). For the **NAND**
version of that board see below.

**Raw NAND** (SpecTek/Micron L85C, marking "PFC52 -10AL"): test build [`t95-h616-u8c-nand2`](https://github.com/well83/t95-h616-android12/releases/tag/t95-h616-u8c-nand2).
On a user's **H616-T95MAX-V4.0** (AXP305) it flashes, boots and works: Wi-Fi, Ethernet, Bluetooth, remote, restart and power off/on
([issue #2](../../issues/2)). **On AXP313A-V2.0 boards with this NAND, 2 boxes out of 2 do not boot it**: it flashes to the end, then the
box shows no sign of life. One of them has the manufacturer's key burned in; on the other the same cause is likely but not confirmed ([issue #4](../../issues/4)).
**Check `sunxi_rotpk` before flashing** ([how](#flashing)). Long-term use is not tested.

A third board, **H61X-T95MAX-AXP313A-V3.0** (PMIC **AXP313A**, Wi-Fi **XR819**, 2.4 GHz only, no Bluetooth, eMMC), uses the same
folder and product as the AXP313A board with three device-tree changes (`tools/t95_axp313_xr819_dts.sh`): Wi-Fi SDIO bank PG
at 3.3 V as in the stock X29 firmware, `sdc1` without UHS modes, `device_type = "btlpm"` for `wireless_switch.ko`. Its own
**release** is `axp313-xr819-b25-final` (before: `axp313-xr819-final` and the test pre-releases `axp313-xr819-test*`), tested
by a 4PDA user (Wi-Fi and LAN). Since b25 the AXP313A board folder keeps the eMMC at 3.3 V in the bootloader (`sdc_io_1v8 = 0`,
no HS200/HS400 while flashing), as the stock iconBIT A32 firmware does: on that user's box `axp313-xr819-final` stopped
flashing at 7% ("fed_nand"); the test build `axp313-xr819-io33` with this change flashed. In Android the eMMC works as before.

Some **H616-T95MAX-V4.0** boards (PMIC AXP806/AXP305) have an **XR819** chip instead of the UWE5622 module (2.4 GHz only,
no Bluetooth). Since b25 the same `b25-final` image covers them: no fixed voltage for bank PG (`allwinner,auto-power-mode`
with kernel `0006`) and `device_type = "btlpm"` are now in `configs/t95-axp806`. Before, the test pre-release
`b24-xr819` had the three XR819 changes. Not yet confirmed by a user with XR819.

**Single image (release `t95-h616-u8c`; test pre-releases from `t95-h616-u3` to `u6-cmd11`).** Board folder `configs/t95-h616`, product `apollo_t95h616`: one image for
the H616-T95MAX-V4.0 and the AXP313A boards with eMMC, as the stock iconBIT A32 firmware does. The kernel device tree is
the AXP313A (AXP1530) one; when U-Boot finds an AXP806 it applies the overlay `dtbo/p1.dts` to its own device tree and,
with patch 16, also to the kernel one. U-Boot takes the flashing voltages from the `axp806_power_sply` /
`axp1530_power_sply` node of the PMIC it finds. Android reads the result in `ro.boot.t95_pmic` and uses light sleep
(s2idle) only on AXP1530. Works on my V4.0 (u7b), on my T95MAX-AXP313A-V3.0 with LG642 (u8c) and on a user's H616-T95MAX-AXP313A-V2.0 (u3). With u3, on one H61X-T95MAX-AXP313A-V3.0 with XR819
it did not flash: it stopped at 7%, and after that failed attempt the box accepted only the stock iconBIT firmware, then our
per-board image again. The cause is not known, so the b25 per-board images stay available for that case, but they still
contain `qw` (see [Removed](#removed)).

**Wi-Fi SV6256P** (iComm/SSV, SDIO ID `3030:3030`, found on some AXP313A boards): driver and fixes are in u8c, but it is
**still to be confirmed**. On a user's board `u6-cmd11` detected the chip, then Wi-Fi switched itself off after a moment; u7b
and u8c have two more changes each, not tested on that chip yet.

Look at the name printed on the board: **H616-T95MAX-V4.0** (this box, PMIC AXP806 or AXP305) with eMMC = files `T95-AXP806-…` (NAND: test build `t95-h616-u8c-nand2` only),
**H616-T95MAX-AXP313A-V2.0** with eMMC = files `T95-AXP313-eMMC-…` (NAND: test build `t95-h616-u8c-nand2` only),
**H61X-T95MAX-AXP313A-V3.0** (Wi-Fi XR819) = files `T95-AXP313-eMMC-a12-b25-xr819-final-…`,
**H616-T95MAX-V4.0** with Wi-Fi XR819 instead of UWE5622 = the same files `T95-AXP806-…` (since b25).
The single image `T95-H616-…` (release `t95-h616-u8c`) is for all of them except NAND.
Internally the two boards are called **T95-AXP806** and **T95-AXP313** (`-eMMC` / `-NAND`). Never flash an image made
for one board on the other: the file names say which board they are for (`T95-AXP806-…`, `T95-AXP313-eMMC-…`;
b23 and test builds: `update.T95-…`; up to b22: `t95axp806` / `t95axp313`).

> [!WARNING]
> T95 boxes ship with different RAM, PMIC and Wi-Fi chips. On another board revision this firmware may
> not boot. See [Going back](#going-back-to-stock-or-another-firmware).

## Flashing

> [!IMPORTANT]
> **Check the key fuse first (`sunxi_rotpk`).** On some boxes the manufacturer's key is burned into the SoC eFuses.
> Such a box only boots firmware signed with that key: my images flash to the end, but then the box shows no sign of
> life. The key cannot be removed. On the firmware you have now, run as root (for example `su` in Termux):
>
> ```
> cat /sys/class/sunxi_info/sys_info
> ```
>
> - `sunxi_rotpk : 0`: no key is burned, you can go on.
> - `sunxi_rotpk : 1`: **do not flash my images**, stay on the firmware that works.
>
> `sunxi_secure : secure` alone is not a problem. Without root: if both the stock A27/A29 and iconBIT A32 boot on your
> box, no key is burned, because they are signed with different keys.

1. **Back up your current firmware** if you have it, or find the stock firmware for your revision.
2. You need a USB A-A (male-male) cable and PhoenixSuit (Windows) or OpenixSuit (Linux).
3. Download from [Releases](../../releases) the single image `T95-H616-a12-u8c-user.img.xz` (release `t95-h616-u8c`, all the
   boards above with eMMC). If it does not flash, the older per-board images are: `T95-AXP806-a12-b25-final-user.img.xz`
   (H616-T95MAX-V4.0 with UWE5622 or XR819, release `b25-final`) or `T95-AXP313-eMMC-a12-b25-final-user.img.xz`
   (H616-T95MAX-AXP313A-V2.0 with eMMC, release `axp313-b25-final`) or `T95-AXP313-eMMC-a12-b25-xr819-final-user.img.xz`
   (H61X-T95MAX-AXP313A-V3.0, release `axp313-xr819-b25-final`), or the `-magisk-` file
   of the same release for root, and decompress it (7-Zip on Windows, `xz -d` on Linux),
   then select the `.img` and choose a full flash (Full Erase).
4. With the box off, hold the reset button (inside the AV jack), connect USB to the PC, and release the
   button after 3–5 s. Flashing starts.
5. The first boot takes about 1–2 minutes.

Without a cable, you can use a microSD card prepared with PhoenixCard (*Product* mode).
**Flashing erases all data on the box.** The `.img` is always a full flash image, not an update that keeps your data.

Since b23 the Android product and device names include the board (`apollo_t95axp806` / `apollo_t95axp313`, single
image: `apollo_t95h616`; before: `apollo_t95` for both), so an OTA package made for one board is rejected on the other. Coming from b22 or older,
flash the full image once.

### Going back to stock or another firmware

This firmware **does not burn keys into the eFuses** (no rotpk: the bootloader prints
`don't have rotpk, skip check`), so the box is not tied to my keys. You can flash stock or any other T95
firmware in secure format (toc0/toc1) the same way. FEL mode (reset button + USB) lives in the SoC ROM and
cannot be erased, so the box can always be recovered. If your box already has the manufacturer's key burned in
(`sunxi_rotpk : 1`), only firmware signed with that key will boot.

> [!IMPORTANT]
> **Secure bit.** The image is in secure format: while flashing, the bootloader prints
> `burn sboot ok, set secure bit`. On my box, as on most T95 H616 boxes with stock firmware, the SoC was
> already in secure mode from the factory, so nothing changes. If your box shipped with **non-secure**
> firmware, flashing turns secure mode on **permanently**. After that, the box only boots secure firmware
> (toc0/toc1), signed with any key as long as `sunxi_rotpk` is 0 ([see above](#flashing)). To check before flashing: the stock firmware is secure if its image
> contains `toc0.fex`/`toc1.fex` (not just boot0/u-boot), or check the UART log.

## Usage notes

- **ADB over the network only**. Go to *Settings → Device Preferences → About*, tap *Build* 7 times, then
  open *Developer options* and turn on *USB debugging*. `adbd` then listens on port 5555:
  `adb connect <box-ip>:5555`, then confirm the computer on screen with the remote. ADB is off by default.
  ADB does not work over USB because the T95 USB0 port is host-only (no ID pin); the A-A cable is only
  for flashing.
- A short press on power puts the box to sleep; a long press opens the power menu. *Power off* is a deep
  standby (U-Boot + BL31), not a full power cut: the power supply stays live and the remote turns the box back
  on. To cut power completely, unplug the power supply.
- On first boot, Bluetooth may start ~5 s late; it recovers by itself.
- Downloader (AFTVnews) is a free, closed-source app with ads (AdMob/Meta). Uninstall its updates or
  disable it if you don't want it.
- Arc Launcher is rebuilt and signed with my key, so updates from its author won't install over it. It is
  updated together with the firmware.
- VLC changed from the VideoLAN APK to the F-Droid build in b21 (different signature): if you updated VLC on b20 or
  older, the update in `/data` is dropped after flashing b21.
- Aurora Store 4.8.6 (u7b) has its developer's signature, not the F-Droid one, so the main F-Droid repository does not update
  it. To update it, add `https://gitlab.com/AuroraOSS/AuroraStore` to Obtainium (file `AuroraStore-<version>.apk`, not `-hw` or
  `-preload`) or the IzzyOnDroid repository to F-Droid.
- VP9 video in 4K works up to 30 fps: the Allwinner decoder refuses 4K at 60 fps. If SmartTube keeps loading on such a video,
  limit the video format to 1080p 60 fps in its settings.
- This is a user build: no root access for the user and no UART shell (images before u7b contain the `qw` root daemon, see
  [Removed](#removed)). Since b19 there is also a **Magisk** variant (`-magisk`):
  the same build with a Magisk-patched `boot.img`; install the Magisk app from its GitHub page to manage root.

## Building from source

### Base

The official Orange Pi Zero 3 sources, **H618-Android12-Src** (Orange Pi Google Drive, 2023-07-13, archive
`H618-Android12-Src.tar.gz{aa..ar}`; the md5 from the Orange Pi folder matches).
In the sources the Zero 3 board is called **p2** (product `apollo_p2`). The repository adds the board configurations
**t95-axp806** and **t95-axp313** (longan folders describing the hardware: device tree, DRAM, PMIC; based on p2) and the products **apollo_t95axp806** and **apollo_t95axp313** (Android),
plus the single-image test board **t95-h616** / **apollo_t95h616**, which share `device/softwinner/apollo/t95-common`. Build host: Ubuntu 22.04.

**Signing keys are not included.** Generate your own (`tools/gen_app_keys.sh` for the app keys,
`dragonsecboot` for `toc_keys`).

### Files

| File | Contents |
|---|---|
| `longan/device/config/chips/h618/configs/t95-axp806/` | ready board folder `t95-axp806` (copy it into the sources; called `t95` up to b22): `configs/p2` (Zero 3) + changes: kernel `board.dts` (AXP806, eMMC DDR52, gmac1 + AC200, LEDs, VBUS PH8, USB0 host, IR fe02, OPP…), `sys_config.fex` (DRAM from stock T95), `uboot-board.dts` |
| `patches/03a-device-apollo-t95-vs-p2.patch` | device `apollo-t95` = copy of `apollo-p2` + changes (split into the two boards by patch 14) (BoardConfig, sepolicy, FD655, IR keymap, HDMI 1080p, NetworkStack RRO, WebView overlay, `apps/Android.mk`) |
| `patches/03b-product-apollo_t95-vs-p2.patch` | `apollo_t95.mk` = copy of `apollo_p2.mk` + changes |
| `patches/04-aw-fixes-64bit-security.patch` | Allwinner fixes: 64-bit build (modules depending on 32-bit blobs → 32-bit, printf/types, ABI dumps, HDR10+), security (unauthenticated network ADB, `platform_app mlstrustedsubject`, `service_contexts`, `/dev/watchdog`), `AndroidProducts.mk`, `pack4dist`, patch level 2025-01-01 |
| `patches/05-aosp-security-r34-r69.patch` | AOSP security patches android-security-12.0.0_r34 → r69 (27 projects), including resolved conflicts and `make update-api`. Also contains one T95 line in `system/bt/btif/src/btif_dm.cc` (BT name from `bluetooth.device.default_name`) |
| `patches/06-flauncher-v2025.07.001-t95.patch` | [FLauncher](https://github.com/osrosal/flauncher) (tag v2025.07.001): highlight animation off by default. Build: Flutter 3.24.5, JDK 17, `flutter build apk --release --split-per-abi --target-platform android-arm64` |
| `patches/08-poweroff-menu-t95.patch` | power off and menu: long press on power opens Power off / Restart (`apollo-t95` overlay `config.xml`); SystemUI `GlobalActionsDialogLite` buttons selectable with the remote arrows (focus, white frame); FD655 turns off at shutdown (`fd655.rc` on shutdown); SELinux: audio.routing, dontaudit installd |
| `patches/09-rtc-axp806-offctl-t95.patch` | fix for the RTC reset (b16): U-Boot (`pmu_axp806.c`) and the kernel (`axp2101.c`) clear bit 4 of AXP806 register 0x32 (OFF_CTL), which the binary sboot sets. With it set, every SoC reset cleared the whole RTC domain. See [Power off](#power-off) |
| `patches/10-b19-t95-axp313.patch` | b19: DocumentsUI (the `TvdFileManager` override removed it), SELinux: apps read the CPU temperature (`sysfs_thermal`, `sysfs_temp`). For the AXP313A board: `PRODUCT_BOARD` from `T95_BOARD` (replaced by the two products of patch 14), light sleep s2idle (`axp313-s2idle.rc`, `/sys/power/mem_sleep` → `sysfs_power`), BCM43342 in `libhwinfo.c`, AP6334 `config.txt` with ccode XZ/11. Test builds only (`T95_LOGGER=1`): log collector `t95log` (dmesg/logcat to `/sdcard/T95_LOG`) |
| `patches/11-b21-t95.patch` | b20/b21: animations 0.5x by default (SettingsProvider overlay `defaults.xml`), Bluetooth LE local privacy only if the controller supports LL privacy (`btif_dm.cc`), Arc Launcher in place of FLauncher (`apps/Android.mk`, `apollo_t95.mk`), VLC from F-Droid. The wallpaper is made by `tools/t95_wallpaper.py` |
| `patches/12-arclauncher-1.0.10-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.0.10): dark default background; since b23 (1.0.10-t95.4) no default Favorites (the home screen opens on All Apps) and the focus highlight always on (`FocusHighlightStrategy.alwaysTraditional`). Build: Flutter 3.41.9, `flutter build apk --release --flavor play --split-per-abi --target-platform android-arm64` (the `play` flavor has no self-updater) |
| `patches/07-kernel-5.4.302/` | kernel 5.4.125 → 5.4.302 (since b18): ACK merge script, resolved conflicts, 0001–0003 (0003 = fix for the hang after sleep), AXP313A board only: 0004 = BCM43342 in bcmdhd, 0005 = Wi-Fi host-wake no longer a wakeup source (`oob_wake=0`, fixes s2idle); since b25 (t95-axp806, t95-h616): 0006 = voltage mode of pin banks without `vcc-pX` from `PIO_POW_VAL`; since u4 (t95-h616): 0007 = `CAP_SYS_RAWIO` check restored for `/dev/mem` and `/dev/port`, 0008 = `ssv6x5x` driver (iComm SV6256P Wi-Fi); since u4-iec3: 0009 = `bcmdhd` without `MFP` (the LG642/BCM43342 firmware has no PMF); since u5: 0010 = `CRYPTO_LZ4` (zram compresses with lz4; before, writing `lz4` to `comp_algorithm` failed and zram fell back to lzo-rle); since u6-nand1: 0011 = NAND SpecTek/Micron L85C («PFC52 -10AL») at 40 MHz like the stock firmware and iconBIT A32 (was 75 MHz); since u8c: 0012 = `ssv6x5x` advertises `MFP_CAPABLE` (PMF, WPA3; not tested on that chip). See [Kernel](#kernel) |
| `patches/13-b23-t95.patch` | b23: Allwinner background manager without blocks (`device/softwinner/common/config/awbms_config`: `blockBroadcast`, `skipService` false), so user apps receive `BOOT_COMPLETED` and can start services; Arc comment in `apps/Android.mk` |
| `patches/14-split-boards-t95axp806-t95axp313.patch` | b23: one product per board. `apollo_t95.mk` → `t95-common/t95_product.mk` (shared), new `apollo_t95axp806.mk` / `apollo_t95axp313.mk`, device folders `apollo-t95axp806` / `apollo-t95axp313` (BoardConfig, `system/`, camera), apps, overlay, sepolicy, `t95/`, `t95log/` moved to `t95-common`. Contains renames: apply it with `git apply` |
| `patches/15-b24-fd655-boot.patch` | b24: the front display shows `boot` a few seconds after power-on, as the stock firmware does (`fd655.rc`: `on early-init`); before, it stayed dark until the clock service started (10–15 s) |
| `longan/device/config/chips/h618/configs/t95-axp313/` | board folder for H616-T95MAX-AXP313A-V2.0: AXP313A (as on the Zero 3), DRAM from the stock A29 firmware, AP6334 32 kHz clock, NAND pins; since b25 eMMC at 3.3 V in the bootloader (`sdc_io_1v8 = 0`, `pc_bias` 3300, as iconBIT A32); generated by the two `t95_axp313_*` tools |
| `patches/16-t95h616-unica.patch` | single test image (pre-release `t95-h616-u3`): product `apollo_t95h616` / device `apollo-t95h616` (`dragon_toc.cfg` with the `dtbo` item in toc1, because the box boots secure), `axp1530-s2idle.rc` (s2idle only when `ro.boot.t95_pmic` = `axp1530`), U-Boot: the PMIC overlay of the boot_package is applied to a copy of the device tree (on error the device tree stays as it was) and also to the kernel device tree (`sunxi_replace_fdt.c`). On the per-board images the U-Boot change does nothing (no `dtbo`, or PMIC = `pmu0`) |
| `longan/device/config/chips/h618/configs/t95-h616/` | board folder of the single image: `sys_config.fex` = t95-axp806 (DRAM `select_mode` 0 as iconBIT A32) + `[axp1530_power_sply]`; kernel `board.dts` = t95-axp313 (AXP1530) + bank PG auto, `device_type = "btlpm"`, `/firmware/android/t95_pmic`; `dtbo/p1.dts` = AXP806 overlay (regulators of t95-axp806); `uboot-board.dts` with `axp806_power_sply` / `axp1530_power_sply` |
| `patches/16a-b25-system-sounds.patch` | b25: *System sounds* switch back in *Display & Sound* (`DisplaySoundFragment.java`: Allwinner removed the preference), click sounds off by default (SettingsProvider overlay `def_sound_effects_enabled`) |
| `patches/17-b25-t95.patch` | b25: default screensaver = Arc Launcher clock (`config_dreamsDefaultComponent`; Allwinner sets `com.android.dreams.web`, which is not in the firmware), front display `boot` with a lowercase `o` (`fd655.sh`), `apps/Android.mk` comments for Arc 1.2.0, SmartTube 32.68, F-Droid 2.0.2 |
| `patches/17a-arclauncher-1.2.0-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.2.0), since b25 (1.2.0-t95.1): the changes of patch 12 + `screensaver.xml` with `settingsActivity` `com.omeda.arc/.MainActivity` (upstream still points to `me.efesser.flauncher`). Build as patch 12 |
| `patches/18-u4-iec1-hdmi-passthrough.patch` | u4-iec1 (test pre-release `t95-h616-u4-iec1`): HDMI audio passthrough. Audio HAL `homlet/h618`: the raw format goes to the mixer control `audio data format` of the sunxi_v2 kernel (the HAL looked only for `hdmi audio format Function`, which does not exist here); compressed DIRECT streams are refused, so AudioFlinger reopens them through its SPDIF wrapper (IEC61937), recognised in `out_write`; E-AC3, TrueHD (`MAT`) and the reset of the IEC61937 detection after standby fixed. Audio policy: `AUDIO_FORMAT_IEC61937` profile (stereo / 7.1, 32–192 kHz). `vendor.mediasw.sft.rawdata=HDMI_RAW` |
| `patches/19-u4-iec2-audio-getaudioport-null.patch` | u4-iec2 (test pre-release `t95-h616-u4-iec2`): u4-iec1 + fix of an audio HAL crash. `audio.primary.apollo` declares API 7.0 but sets neither `get_audio_port` nor `get_audio_port_v7`; the HIDL wrapper (`hardware/interfaces/audio/core/all-versions/default/Device.cpp`) called the NULL pointer on every device connection (`getAudioPort` from AudioPolicyManager) and the audio HAL crashed (pc=0). Now it returns `NOT_SUPPORTED`, as in LineageOS (reported by waploga) |
| `patches/20-u4-iec3-iec61937-direct.patch` | u4-iec3 (test pre-release `t95-h616-u4-iec3`): u4-iec2 + HDMI passthrough fixes found by waploga. Allwinner changed `audio_is_linear_pcm()` (`system/media`, `audio.h`) so that IEC61937 counts as linear PCM: `AudioTrack::set()` then did not force `DIRECT` and IEC61937 tracks went to the PCM mixer (`isTrackAllowed_l: invalid format`). Now `AudioTrack.cpp` forces `DIRECT` (and drops `FAST`) for `AUDIO_FORMAT_IEC61937`; `audio.h` is unchanged. `audio_policy_configuration.xml`: `HDMI Out` in `attachedDevices` of the primary module |
| `patches/21-u4-iec3-wpa-supplicant-no-sha256-akm-without-pmf.patch` | u4-iec3: Wi-Fi LG642 (BCM43342) on routers with 802.11w "optional". The supplicant HIDL `setKeyMgmt()` adds PSK-SHA256 to every WPA-PSK network and `wpa_supplicant` chose it; the old Broadcom firmware cannot associate with it (`ASSOC-REJECT status_code=1`). Now, if the driver has no BIP (no PMF possible), `wpa_supplicant.c` does not pick PSK-SHA256 / 802.1X-SHA256 when plain PSK / 802.1X is offered too. Chips with PMF support are not affected. Goes together with kernel 0009 |
| `patches/17b-arclauncher-1.2.2-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.2.2), since u5 (1.2.2-t95.1): the same changes as patch 17a on 1.2.2 (disabled apps hidden, HOME goes back to the top, no blur layer when blur is off, focus and grid fixes). Since 1.2.2 the `play` flavor picks the wallpaper file with the system picker (DocumentsUI) and no longer asks for photo and video permissions. Build as patch 12 |
| `patches/22-u6-no-aw-zram-flush-at-boot.patch` | u6: no Allwinner zram flush at boot (`ActivityManagerService.java`). On boxes below 2 GB it marked all zram pages idle right after boot and wrote them to the backing file on the eMMC (~200 MB at every boot on a 1 GiB box), so the first app launches after boot read them back from flash (A/B test on the 1 GiB box: first launch median 3285 vs 2895 ms, peaks of 7–9 s). On 2 GB boxes (no backing device) the thread checked `backing_dev` every 30 s forever. The AOSP writeback of idle pages stays on. The stock A29 firmware has no writeback at all |
| `patches/23-u6-uboot-bootdelay1-ctrlc.patch` | u6: U-Boot waits 1 s (`bootdelay=1` in `device/softwinner/apollo/common/system/env.cfg`, the env used by the Android `pack`) and stops only with Ctrl+C (`AUTOBOOT_KEYED`; in U-Boot 2018.07 `AUTOBOOT_KEYED_CTRLC` does not stop the autoboot, so `common/autoboot.c` gets the upstream check, plus a guard against an overflow when there are no stop strings). Other characters, e.g. noise on a floating UART RX line, do not stop the boot |
| `patches/24-u5-apps-obtainium-aurora-localsend.patch` | u5: `apps/Android.mk` and `t95_product.mk`: Obtainium 1.7.4, Aurora Store 4.8.4 and LocalSend 1.18.2 (F-Droid builds, they update from F-Droid), SmartTube 32.80 stable (GitHub build: it updates from inside the app), F-Droid 2.0.3, comments for Arc 1.2.2-t95.1 |
| `patches/25-u6-nand1-uboot-nand-l85c-40mhz.patch` | u6-nand1: U-Boot NAND driver, SpecTek/Micron L85C (`FxxL85C71KSBAB`, `MT29F128G08CBEBB3W`, ID `2C 84 64 3C A9 04`) at 40 MHz instead of 75 MHz, like the stock A29 firmware and iconBIT A32 (same change as kernel `0011`). The `u6-nand1` test image also set `eraseflag = 0x11` (full NAND erase on flashing; since u8c-nand2 see patch 37). NAND test images also add a `TOC0_NAND0000000` entry (= `toc0.fex`) for OpenixSuit only while it is built; the eMMC images keep `eraseflag = 1` |
| `patches/17c-arclauncher-1.3.0-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.3.0), since u7b (1.3.0-t95.1): the changes of patch 17b on 1.3.0 (the dark default background is now the upstream default). Build as patch 12 |
| `patches/26-remove-qw-root-daemon.patch` | u7b: removes `qw`, the renamed `su` daemon of the Allwinner SDK that ran as root (`homlet.mk`), and all its SELinux rules. Only the DragonBox/DragonAging factory tests used it |
| `patches/27-u7-ssv-wifi-raw-audio.patch` | u7b: Wi-Fi SV6256P (`wifi.direct.interface` = `p2p0` as in a stock firmware with this chip, `online_reset = 0`: no automatic chip reset; to be confirmed); audio policy without the AC3/E-AC3/DTS profiles that are not packed in IEC61937 (they were sent to the PCM mixer or to HDMI unpacked: use the IEC packer in Kodi). The SDIO part (`ctl-spec-caps = <0x408>` on `sdc1`: timeout for the 1.8 V switch) is in the board folders |
| `patches/28-u7-apps.patch` | u7b: `apps/Android.mk`: Arc Launcher 1.3.0-t95.1, SmartTube 32.99, LocalSend 1.19.1, Aurora Store 4.8.6 (GitLab release; 4.8.4 crashed while scrolling its home page) |
| `patches/29-remove-systemmix-root-service.patch` | u8c: removes `systemmix`, an Allwinner service running as root that carries out requests (properties, mounts, file operations) without checking the caller, and its SELinux rules |
| `patches/30-cec-volume-fixes-ignore-tv-standby.patch` | u8c: HDMI-CEC: volume fixes from AOSP (a single failed message no longer makes the box give up); with *Device auto power off* set to off, the box ignores the TV's standby command (default unchanged). Not tested on a CEC TV yet |
| `patches/31-ssv6x5x-cfg-drop-flash-bin-path.patch` | u8c: Wi-Fi SV6256P: removes `flash_bin_path` from the driver configuration (too long for its parser, not used by the stock firmware). Not tested on that chip |
| `patches/32-u8b-tvsettings-all-files-access.patch` | u8c: TvSettings: the *All files access* page, missing in Android 12 TV. File managers such as Material Files need it to show USB drives |
| `patches/33-u8b-systemui-bouncer-null-on-sleep.patch` | u8c: SystemUI crash while going to standby (null `mBouncer`) |
| `patches/34-u8b-settingslib-suggestions-detached-fragment.patch` | u8c: Settings crash when leaving them quickly |
| `patches/35-u8b-audio-no-clicks-when-system-sounds-off.patch` | u8c: no more clicks from the remote when system sounds are off |
| `patches/36-u8c-wifi-bcm-hal-stale-command.patch` | u8c: Broadcom Wi-Fi HAL (bcmdhd): crash of the Wi-Fi service every time Wi-Fi was turned off |
| `patches/37-u8c-nand2-uboot-full-erase-only-on-nand.patch` | u8c-nand2: U-Boot erases the whole storage on flashing only if it is NAND (`0x11`, factory bad block marks kept, also instead of the `0x12` sent by OpenixSuit "Full Erase"); eMMC unchanged. In the same build `model` in the t95-h616 device trees (U-Boot and kernel) is `sun50iw9 T95 H616`: the precompiled Allwinner NAND code stops with 0 blocks if it does not start with `sun` (issue #2) |
| `tools/bl31_t95_patch.py` | creates `bin/bl31_<board>.bin` (`bl31_t95-axp806.bin`, `bl31_t95-axp313.bin`; `pack` picks it by board name) from `bl31.bin`: skips the H618-only "hardware check" (0x1F4C). With `--fakeoff` it also adds the old power-off workaround of b13–b15 (PSCI SYSTEM_OFF, 0x1CF0..0x1D00), not needed since b16 |
| `tools/t95_board_dts.py` | generates the t95-axp806 `board.dts` from p2 (output already in `configs/t95-axp806`) |
| `tools/t95_sys_config.py` | generates the t95-axp806 `sys_config.fex` from p2 + the stock T95 `sys_config.fex` |
| `tools/gen_app_keys.sh` | generates your own app keys (platform/media/shared/networkstack/releasekey) |
| `tools/t95_bootsound.py` | sets the boot sound volume in `bootanimation.zip` (b19: `-24` dB) |
| `tools/t95_wallpaper.py` | creates the default system wallpaper (dark gradient, b20+) in the `t95-common` overlay (needs Pillow) |
| `tools/magisk-boot.sh` | root variant: patches `boot.img` of the signed target files with Magisk, re-signs vbmeta with your AVB key; then run `pack -v` |
| `tools/check_backdoors.py` | checks the signed target files after `pack4dist` and exits with an error if it finds a known backdoor or factory-test component, a root service that is not in the reviewed list, setuid files, test keys or a debuggable build |
| `tools/t95_axp313_board_dts.py`, `tools/t95_axp313_sys_config.py` | generate `board.dts` and `sys_config.fex` of `configs/t95-axp313` from p2 (+ the stock `sys_config.fex` of that board) |
| `tools/t95_axp313_xr819_dts.sh` | Wi-Fi XR819 variant of `configs/t95-axp313` (H61X-T95MAX-AXP313A-V3.0; up to b24 also `configs/t95-axp806` for b24-xr819): bank PG at 3.3 V, `sdc1` without UHS, `device_type = "btlpm"` (needed by `wireless_switch.ko`) |

Comments inside the patches and tools are in Russian (the project was first published on 4PDA).

### Steps

Clone this repository next to the extracted `H618-Android12-Src` folder:

```sh
git clone https://github.com/well83/t95-h616-android12.git
cd H618-Android12-Src
cp -a ../t95-h616-android12/longan .                         # board folders configs/t95-axp806, t95-axp313, t95-h616
cp -a device/softwinner/apollo/apollo-p2 device/softwinner/apollo/apollo-t95
cp    device/softwinner/apollo/apollo_p2.mk device/softwinner/apollo/apollo_t95.mk
bash ../t95-h616-android12/patches/07-kernel-5.4.302/merge-ack-5.4.302.sh longan/kernel/linux-5.4 ~/k302   # kernel 5.4.302
git -C ~/k302/linux-5.4 am $PWD/../t95-h616-android12/patches/07-kernel-5.4.302/{000[4-9],001[012]}-*.patch   # since b25: 0004-0006, since u4: 0007-0008, since u4-iec3: 0009, since u5: 0010, since u6-nand1: 0011, since u8c: 0012
rsync -a --delete --exclude=.git ~/k302/linux-5.4/ longan/kernel/linux-5.4/
for p in 03a 03b 04 05 08 09 10 11 13 14 15 16 16a 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37; do git apply -p1 ../t95-h616-android12/patches/$p-*.patch; done   # 14: git apply only (renames)
B=device/softwinner/apollo/common/media/bootanimation/bootanimation.zip
python3 ../t95-h616-android12/tools/t95_bootsound.py $B $B.new -24 && mv $B.new $B   # boot sound -24 dB
python3 ../t95-h616-android12/tools/t95_wallpaper.py device/softwinner/apollo/t95-common/overlay/frameworks/base/core/res/res
python3 ../t95-h616-android12/tools/bl31_t95_patch.py longan/device/config/chips/h618/bin/bl31.bin \
        longan/device/config/chips/h618/bin/bl31_t95-axp806.bin
```

App APKs go in `device/softwinner/apollo/t95-common/apps/<Name>/`. Extract the native libraries from
each APK into `apps/<Name>/lib/arm64/`; see `apps/Android.mk`, which also lists the SHA-256 of each APK:
ArcLauncher (built with patch 17c since u7b; patch 17b for 1.2.2 in u5/u6; patch 17a for 1.2.0 up to u4; patch 12 for 1.0.10 up to b24; FLauncher with patch 06 up to b19), MaterialFiles 1.7.5 (F-Droid),
CromiteWebView 153.0.8010.37 (arm64 SystemWebView), SmartTube 32.99 stable (GitHub build), VLC 3.7.2 arm64 (F-Droid build), Downloader 2.0.4
(+ `split_config.*`), F-Droid 2.0.3, Obtainium 1.7.4 arm64, LocalSend 1.19.1 arm64 (F-Droid builds), AuroraStore 4.8.6 (GitLab release).

Keys: put your own `toc_keys` in `vendor/security/toc_keys` (secure boot, vbmeta) and generate your own
app keys:

```sh
bash ../t95-h616-android12/tools/gen_app_keys.sh $PWD /a/safe/place
```

Build:

```sh
cd longan && ./build.sh autoconfig -o android -i h618 -b t95-axp806 -n default -k linux-5.4 -a arm64 && ./build.sh && cd ..
source build/envsetup.sh && lunch apollo_t95axp806-user && make -j10 && pack4dist -v
# image: longan/out/h618_android12_t95-axp806_uart0_secure_v0.img
```

> [!NOTE]
> Don't pipe the output of `./build.sh` (`| grep`, `| head`): the build hangs.

Root variant (after the build above): `bash ../t95-h616-android12/tools/magisk-boot.sh Magisk-v30.7.apk && pack -v`.

AXP313A board: the b25 releases use the kernel with 0001-0005 (0006 does nothing there: no `allwinner,auto-power-mode` in its
device tree). Copy the Wi-Fi/BT firmware of
that board from its stock `/vendor/etc/firmware` (`fw_bcm43342_ag*.bin`, `nvram_ap6334.txt`, `bcm43342a1.hcd`;
not included, Broadcom license) into `hardware/aw/wireless/partner/ampak/firmware/ap6334/`, create
`bin/bl31_t95-axp313.bin` with `tools/bl31_t95_patch.py` (as for t95-axp806), then build with `-b t95-axp313` and
`lunch apollo_t95axp313-user`. Image: `longan/out/h618_android12_t95-axp313_uart0_secure_v0.img`.
For H61X-T95MAX-AXP313A-V3.0 (XR819) run `tools/t95_axp313_xr819_dts.sh` on `configs/t95-axp313` before that build
(keep a copy of the two `board.dts` and restore them afterwards).
Since b25 the t95-axp806 build covers the H616-T95MAX-V4.0 with XR819 too (no script needed).

Single image: kernel with 0001-0006 (since u4: 0001-0008, since u4-iec3: 0001-0009, since u5: 0001-0010, since u6-nand1: 0001-0011, since u8c: 0001-0012), the AXP313A Wi-Fi/BT firmware as above, `bin/bl31_t95-h616.bin` (same tool),
then build with `-b t95-h616` and `lunch apollo_t95h616-user`. Image: `longan/out/h618_android12_t95-h616_uart0_secure_v0.img`.
Check in the UART log at boot: `sunxi overlay merged ok` and `kernel fdt: sunxi overlay merged ok` on AXP806 boards,
`not need merged sunxi overlay` on AXP313A boards.

### Kernel

The release build (since b18) uses kernel **5.4.302**. The Allwinner kernel from H618-Android12-Src (5.4.125)
is Android Common Kernel (ACK) android12-5.4 + the Allwinner BSP, so the update is a `git merge` with the
ACK branch, not a set of patches (`patches/07-kernel-5.4.302/`):

- `merge-ack-5.4.302.sh` downloads ACK (~3–4 GB, history since 05/2021), creates an `aw-base` branch
  (ACK commit 73e6d86c3, the closest to the AW kernel, + the AW tree), merges android12-5.4.302_r00
  (250657e3e), resolves 11 conflicts (`resolved/` holds the files after resolution) and applies:
  - 0001: `sun50i-cpufreq-nvmem.c` = the whole AW version (the merged file does not build);
  - 0002: `drivers/mmc/core` = the AW version;
  - 0003: **fix for the hang after sleep** (see below);
  - AXP313A board only: 0004 (BCM43342 firmware name) and 0005 (`bcmdhd` parameter `oob_wake`, default 0: the
    level-triggered Wi-Fi host-wake IRQ fired as soon as s2idle started and kept CPU0 stuck for minutes).
  - since b25 (t95-axp806, t95-h616): 0006 (`pinctrl-sunxi`): banks listed in the `allwinner,auto-power-mode` property
    of the `pio` node and without a real `vcc-pX` supply get their voltage mode from the voltage detected by the SoC
    (`PIO_POW_VAL`). Bank PG (Wi-Fi SDIO) is 1.8 V with UWE5622/LG642 and 3.3 V with XR819, so one image works with both.
  - since u4 (t95-h616): 0007 (`drivers/char/mem.c`): the BSP had commented out the `CAP_SYS_RAWIO` check for
    `/dev/mem` and `/dev/port`; 0008: `ssv6x5x` driver for the iComm SV6256P (SSV6006C) SDIO Wi-Fi (`CONFIG_SSV6X5X=m`),
    based on cdhigh/armbian_sv6256p (kernel 6.x) and backported to 5.4, with the Allwinner power/rescan glue. The
    Android side (libhwinfo, `libwifi-hal-ssv`, firmware and `ssv6x5x-wifi.cfg`) was already in the BSP.
- The AW tree must be clean (freshly extracted, never built). Apply patch 09 **after** copying the merged
  tree into `longan/kernel/linux-5.4`. When switching between kernel versions, delete
  `longan/out/kernel/{build,staging}` first, otherwise clang crashes on the old config.

**The hang after sleep (0003).** With 5.4.302 the box resumed from sleep and hard-locked a few seconds later
(all CPUs, interrupts off, at a random point). A bisect over the ACK history found it: 5.4.288 good,
5.4.290 bad. 5.4.290 brought upstream 2f8dea1692ee "hrtimers: Handle CPU state correctly on hotplug",
which moves the reset of the per-CPU hrtimer state into a callback on the `CPUHP_AP_HRTIMERS_DYING`
hotplug step. ACK android12-5.4 had reverted the commit that adds that step (5c0930ccaad5, for ABI
reasons), so the callback never runs: after suspend the secondary CPUs come back with stale timer state
and the system locks up. 0003 restores the reset in `hrtimers_prepare_cpu()`. This is an ACK bug and
affects any android12-5.4 device with kernel ≥ 5.4.290 that suspends with CPU hotplug.

The kernel is adapted to the T95 through the longan board configuration
(`longan/device/config/chips/h618/configs/t95-axp806`):

- `linux-5.4/board.dts` (generated by `tools/t95_board_dts.py`): AXP806 instead of AXP1530, eMMC DDR52,
  gmac1/AC200 (twi3, PA10/11), LEDs PH6/7, VBUS PH8, USB0 host, IR fe02/0x40, OPP, SD card detect PI16.
  Since b25 (added by hand): bank PG without `vcc-pg-supply`, with `allwinner,auto-power-mode = <0x40>` (kernel 0006),
  and `device_type = "btlpm"` in `&btlpm` (needed by `wireless_switch.ko` for XR819).
  The compiled dtb was checked against the box's stock `sunxi_t95.dtb`.
- `sys_config.fex` (`tools/t95_sys_config.py`): DRAM/twi/gpio_bias from stock, AXP806 power.
- `uboot-board.dts`: boot_clock 1008, AXP806, `sdc_io_1v8=0`. `pack` does **not** merge `sys_config` into
  the U-Boot DT, so U-Boot values must be written directly in `uboot-board.dts`.
- BL31: the SDK `bl31.bin` doesn't start on H616 because of an H618-only check, so `tools/bl31_t95_patch.py`
  patches it (only the "hardware check"; `--fakeoff` is the old power-off workaround, see below).

To build the original 5.4.125 kernel instead (as in b16), skip the two kernel lines in [Steps](#steps).

### Power off

Allwinner's *fake poweroff* scheme works like this:

1. The kernel (`CONFIG_SUNXI_FAKE_POWEROFF`) writes 0xe to RTC GPR[2].
2. BL31 SYSTEM_OFF changes it to 2 and resets the SoC.
3. U-Boot (`CONFIG_ATF_BOX_STANDBY`) calls SMC 0x8000ff14.
4. BL31 reads GPR[2]==2 and `/box_start_os0` from the DT, then enters standby with IR wake-up.

Up to b15 this did not work on the T95: every reset cleared the whole RTC domain (all GPRs, the time,
ALARM0_DAY), so the flag was lost and the box simply rebooted. With the stock firmware the same box keeps
the GPRs across a reset, so it was not the hardware.

**Cause (found on 11.10.2026):** bit 4 of AXP806 register **0x32 (OFF_CTL)**. The sboot built from the
SDK (its PMIC code is in the binary `spl-pub/board/h616/libsun50iw9p1_sboot.a`) sets it at every boot; the
stock firmware leaves it at 0 (OFF_CTL = 0x26). With bit 4 set, a SoC reset clears the RTC domain. The PMIC
keeps the value until the power supply is unplugged, so even the stock boot chain lost the GPRs after our
firmware had run. Tested by bisection on the box, from U-Boot (`sunxi_axp pmu write 0x32 …`,
`mw 0x0700010c …`, `reset`): 0x26 and 0x24 keep the GPRs, 0x36 and 0x34 clear them. The kernel, BL31,
U-Boot and the reset method were ruled out by swapping in the stock sboot/BL31/U-Boot one at a time.

**Fix (b16, `patches/09`):** U-Boot clears bit 4 right after detecting the AXP806 (before any reset can
happen) and the kernel driver clears it again. The standard Allwinner scheme above now works unchanged, and
the time and reboot flags survive a reboot.

**Old workaround (b13–b15):** `tools/bl31_t95_patch.py --fakeoff` patches PSCI SYSTEM_OFF so that with
GPR[2]==0xe BL31 calls box standby (function 0x1B2C with the saved DT) right away, without a reset. It
still works, but it is a patch to a closed binary and is no longer needed.

There is no separate SCP, not even in stock firmware: standby runs entirely inside BL31 (code in SRAM A2 at
0x20000).

## Other board revisions

T95 boxes exist with other PMICs (for example AXP313A/AXP1530), RAM and Wi-Fi chips. The AXP313A board now has
its own folder, `configs/t95-axp313`, and `configs/t95-h616` tests one image for both PMICs (see [Tested hardware](#tested-hardware)). A revision is described
by its own board folder, like Orange Pi and Radxa do: `longan/device/config/chips/h618/configs/<board>/` with `sys_config.fex`
(DRAM, PMIC voltages, GPIOs), `linux-5.4/board.dts` (kernel DT) and `uboot-board.dts`, plus a small Android
product (`apollo_t95<name>.mk` and a device folder like `apollo-t95axp806`; everything else is shared in `t95-common`). The Zero 3 folder `p2` already describes an AXP1530/AXP313A, so it is a good starting point
for those boxes.

To add a revision, open a pull request with a new folder `longan/device/config/chips/h618/configs/t95-<name>/` and, if you can, the stock
`sys_config.fex`/DTB of that box, photos of the board and a UART log of the first boot. I can only test the
AXP806 board myself, so a new folder is merged after its author confirms that the build boots.

## Security and keys

I **don't publish or share my signing keys**. This ensures no one else can ship an "update" for boxes
running this firmware. If you build your own image, generate your own keys.

## Licenses

- The board folders `longan/device/config/chips/h618/configs/t95-axp806/`, `t95-axp313/` and `t95-h616/` are derived from the Orange Pi /
  Allwinner BSP configuration (`configs/p2`) and keep the license of those files.
- Patches to AOSP, the Allwinner BSP and device trees follow the license of the files they modify
  (mostly Apache-2.0; the kernel and the files in `patches/07-kernel-5.4.302/resolved/` are
  GPL-2.0).
- `patches/06-flauncher-v2025.07.001-t95.patch` is a change to FLauncher, `patches/12-arclauncher-1.0.10-t95.patch`,
  `patches/17a-arclauncher-1.2.0-t95.patch`, `patches/17b-arclauncher-1.2.2-t95.patch` and `patches/17c-arclauncher-1.3.0-t95.patch` are changes to Arc Launcher, all GPL-3.0.
- The tools in `tools/` and the documentation are under Apache-2.0 (see [LICENSE](LICENSE)).
- The apps preinstalled in the image are unmodified (except FLauncher / Arc Launcher) and keep their authors' licenses
  and signatures.

## Credits

Orange Pi (H618 Android 12 sources), Allwinner BSP, osrosal (FLauncher), meddouribadis (Arc Launcher), and the authors of SmartTube,
VLC, F-Droid, Material Files and Cromite.
