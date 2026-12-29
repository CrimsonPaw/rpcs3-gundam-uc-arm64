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
