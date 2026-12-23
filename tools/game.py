"""Which game this project is (Shinseiki Evangelion: Ayanami Ikusei Keikaku with Asuka Hokan Keikaku,
Broccoli/Gainax 2003, SLPM-65334, a DVD): the one place that names the original disc."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISO_NAME = "Shin Seiki Evangelion - Ayanami Ikusei Keikaku with Asuka Hokan Keikaku (Japan).iso"
# Redump SLPM-65334 (= SLPM-66097 Broccoli Best, same image): CRC32 BFA12E9D, DVD-5, 2048-byte sectors
ORIGINAL = os.path.join(ROOT, ISO_NAME)
TEST = os.path.join(ROOT, "test_j.iso")    # the one test disc, rebuilt in place
BOOT = "SLPM_653.34"


def local_path(name, root=ROOT):
    """The extracted copy of a disc file in work/disc ("SLPM_653.34", "DATA.BIN" ...)."""
    return os.path.join(root, "work", "disc", *name.split("/"))
