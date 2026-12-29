# Gundam UC / RPCS3 Linux ARM64 boot investigation

A reproducible investigation of **Mobile Suit Gundam UC (BLJS10154)** on the official Linux ARM64 RPCS3 build. The goal is to isolate the boot fault and propose a minimal upstream fix, not to distribute the game.

## Current observation (2026-12-29)

- Device: AYN Odin 3 Portal, armadaOS, Adreno 830, Vulkan renderer initialized.
- Game: privately dumped BLJS10154; disc EBOOT, `APP_VER=01.00`, SFO `VERSION=01.01`. A privately installed game data/DLC directory is present. A Chinese translation patch is applied to private data; **not yet tested against an unmodified baseline**.
- RPCS3 builds tested: `0.0.44-20787-1d1f4711`, `0.0.44-20776`, `0.0.43-20679-fc0d7a11` (official Linux ARM64 binaries).
- Repeated boot failure: PPU `main_thread` at guest PC `0x00a4f55c` (sometimes `0x00a4f6bc` or `0x00a4f1e8`) reports `VM: Access violation reading location 0x44 (unmapped memory)` and freezes emulation.
- With the whole installed `BLJS10154` game-data directory temporarily absent in an earlier test, the same fault did not appear, **but it remained black for over a minute; this is not a successful boot**. Game data also contains DLC resources and metadata; removing it changes several variables at once.
- Changing PPU LLVM to the static interpreter and temporarily removing savedata did not establish a working boot.
- Android ARMSX3 on another handheld with related private data has been playable; this is **not** a same-device, same-file-hash A/B comparison.

**New controlled reproductions:** with the official `0.0.44-20787` Linux ARM64 binary, SPU LLVM exits with host `SIGTRAP` roughly 13 seconds after launch, even on a game copy with 114 translated assets restored to their verified original hashes and no installed DLC; the whole copy has not yet been proven byte-identical to the disc. The emulator log stops during SPU initialization before a guest VM fault. Temporarily using SPU static interpreter avoided that host exit during a 100-second observation, but the screen stayed black. See [evidence/initial-observations.md](evidence/initial-observations.md) for individual cases and restoration checks. **This host exit and the older guest `0x44` freeze must not be treated as one demonstrated cause.**

**Root cause unknown.** Proximity of the fault to DLC enumeration does not prove that EDAT decryption or a DLC file is defective. The `0x44` address is guest memory, not by itself evidence of a host ARM64 null-pointer bug.

## Reproduce with your own lawful copy

1. Install an official RPCS3 Linux ARM64 build and PS3 firmware. Keep game files, firmware, licenses, saves and encryption keys locally; none belong in this repository.
2. Start the disc's `PS3_GAME/USRDIR/EBOOT.BIN` with an installed game-data/DLC directory matching your copy.
3. Preserve the full `RPCS3.log` *locally*, including the VM thread context; the log is rotated/overwritten on restart. Inspect with `python3 tools/analyze_log.py /path/to/RPCS3.log`. The summary is not automatically publication-safe: inspect it manually before sharing.
4. For A/B tests, change exactly one independent variable in a disposable copy of the RPCS3 user directory. Record the applied `APP_VER`, EBOOT source, PPU hash, game-data file groups, config, fault PC and time. Do not mistake missing fault for reaching a playable title screen.

## Investigation gates

- [x] Reproduced guest-memory read fault on three ARM64 builds (earlier sessions).
- [x] Preserve fresh private logs on controlled baseline and clean-disc-only runs; distinguish host SIGTRAP from older guest VM fault.
- [x] Reproduce host SIGTRAP after removing installed DLC, using original game assets on a separate copy (114 original files hash-verified).
- [ ] Determine native crash backtrace; test whether the 32-GiB mmap refusal under Linux overcommit mode 0 is relevant.
- [ ] Reproduce/minimize the older guest 0x44 freeze separately; separate update metadata/EBOOT from DLC if it recurs.
- [ ] Compare unmodified private game/DLC baseline with patched build for any game-level fault after host crash is resolved.
- [ ] Determine whether the first invalid pointer originates in guest code, RPCS3 syscall behavior or a CPU/SPU implementation difference.
- [ ] Implement and test one justified fix; verify title screen, save load, a mission and extended play independently.

Issue [RPCS3 #17843](https://github.com/RPCS3/rpcs3/issues/17843) concerns misleading EDAT log failures while trying multiple keys and is **not evidence** for this fault. Issue [#15174](https://github.com/RPCS3/rpcs3/issues/15174) reports the same numeric address on Windows in other games; the address alone does not identify the same cause.

## Public-data boundary

Do not commit game executables/assets, modified files, PS3 firmware, DLC/packages, saves, RAP/disc keys, unredacted full logs, device credentials or home-network addresses. The checked-in evidence is a manually redacted excerpt and observations, not a complete RPCS3 bug report. Full logs will be reviewed before any upstream submission.
