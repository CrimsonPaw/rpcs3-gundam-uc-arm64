import unittest
from tools.analyze_log import summarize


class AnalyzeLogTest(unittest.TestCase):
    def test_guest_fault_summary(self):
        sample = """·! 0:00:00 SYS: Version: APP_VER=01.00 VERSION=01.01
·! 0:00:01 SYS: Elf path: /dev_bdvd/PS3_GAME/USRDIR/EBOOT.BIN
·F 0:00:12 {PPU[0x1000000] Thread (main_thread) [0x00a4f55c]} VM: Access violation reading location 0x44 (unmapped memory)
"""
        self.assertEqual(summarize(sample), [
            "version: 01.00 01.01",
            "elf_source: disc",
            "guest_vm_faults: 1",
            "PPU 0x1000000 (main_thread) PC=0x00a4f55c reading 0x44",
        ])

    def test_no_fault_does_not_claim_playable(self):
        self.assertEqual(summarize("normal output"), ["guest_vm_faults: 0"])


if __name__ == "__main__":
    unittest.main()
