"""Phần dùng chung để gọi VieNeu-TTS."""
import hashlib
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent
OUT = GOC / "out"

# Bốn giọng nam miền Nam có sẵn trong vieneu 3.9.2.
GIONG_NAM = ["Adam", "Thái Sơn", "Đức Trí", "Minh Triết"]
GIONG_PHUC = "Adam"   # đổi chỗ này sau khi nghe thử và chọn xong


# VieNeu đổi số thành chữ theo kiểu Bắc ("một nghìn"). Phúc nói "ngàn".
AM_NAM = {"nghìn": "ŋˈaː2n"}


def mo_may():
    from vieneu import Vieneu
    print("Đang nạp VieNeu-TTS (lần đầu sẽ tải model về máy)...", file=sys.stderr)
    # backend="onnx" chạy bằng CPU. Giữ fp32: int8 cần chip x86 có VNNI.
    return Vieneu(backend="onnx", precision="fp32")


def dau_van_tay(*phan: str) -> str:
    return hashlib.sha256("\0".join(phan).encode()).hexdigest()[:16]


def dau_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
