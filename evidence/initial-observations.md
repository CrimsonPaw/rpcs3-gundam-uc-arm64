# Initial evidence (manually redacted excerpts)

Earlier separate boot sessions, official Linux ARM64 builds, game ID `BLJS10154`:

```text
SYS: Version: APP_VER=01.00 VERSION=01.01
SYS: Elf path: /dev_bdvd/PS3_GAME/USRDIR/EBOOT.BIN
PPU[0x1000000] Thread (main_thread) [0x00a4f55c] VM: Access violation reading location 0x44 (unmapped memory)
SYS: Emulation has been frozen!
```

Another run stopped at guest PC `0x00a4f6bc`; static interpreter run at `0x00a4f1e8` with the same `0x44` read. Time-to-fault depends on cold/warm compilation and varies; do not compare only elapsed time. A second PPU thread (`DlcPackageManager`) was enumerating `/dev_hdd0/game/BLJS10154/USRDIR/system/packagelist/*.plist.edat` in nearby log lines. This is correlation, not a demonstrated causal call chain.

The original full logs were rotated after those runs. We need a fresh unmodified full-context capture before posting an upstream issue. No private game files or keys are included here.

## Controlled round 1 (2026-12-29, official `0.0.44-20787-1d1f4711`)

The current blocker is different from the older guest exception. All runs used disc EBOOT `PPU-c56b3d450178d4b3e50707380ae8d5a4750de06e` and Vulkan initialization on Adreno 830. Full logs remain private. A clean game copy restored **114/114 original files by SHA-256** from the user's pre-translation backup; the 250 other files in the copy were not part of that backup. No conclusion about complete byte-identical original disc image is claimed.

| Test | Game data | Installed game data / DLC | SPU decoder | Result |
| --- | --- | --- | --- | --- |
| full-dlc-baseline | translated | installed | LLVM | Host `SIGTRAP` at ~13s, no guest `0x44` line |
| spu-static | translated | installed | static interpreter | Still black after 100s; no SIGTRAP or guest `0x44`; **not playable** |
| packagelist-absent | translated | installed except packagelist hidden in disposable copy | LLVM | Host `SIGTRAP` at ~13s |
| clean-base-full-dlc | restored original game assets | installed | LLVM | Host `SIGTRAP` at ~13s |
| clean-base-no-dlc | restored original game assets | absent | LLVM | Host `SIGTRAP` at ~13s; no installed-title path in log |

For the final case, systemd-coredump records `SIGTRAP` (`TRAP_BRKPT`) in an SPU thread. The kernel separately reports `__vm_enough_memory: ... bytes: 34359738368 not enough memory for the allocation` at startup. Device had `vm.overcommit_memory=0` and a ~22.9 GB commit limit at the time. **It is not yet proven that the mapping refusal causes the SPU trap.** RPCS3 source has a 32-GiB `s_hook` mapping at [`vm.cpp`](https://github.com/RPCS3/rpcs3/blob/master/rpcs3/Emu/Memory/vm.cpp), while [`shm::map`](https://github.com/RPCS3/rpcs3/blob/master/rpcs3/util/vm_native.cpp) maps file-backed memory; investigate this before patching. Raw coredumps and logs are not uploaded.

After each experiment, the original game and DLC directory inodes were verified restored and the SPU decoder was back to LLVM. All disposable copies are kept locally, not committed.
