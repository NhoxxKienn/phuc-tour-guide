#!/usr/bin/env python3
"""Đọc cùng một đoạn bằng nhiều giọng để chọn giọng cho Phúc."""
import argparse
import time
from pathlib import Path

from giong import AM_NAM, GIONG_NAM, GOC, OUT, mo_may
from van_ban import nap_phat_am, sua_phat_am, tach_muc, ten_file


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--giong", nargs="+", default=GIONG_NAM, help="tên giọng có sẵn")
    p.add_argument("--mau", type=Path, help="file ghi âm 3-8 giây để nhân bản, thử thêm một giọng")
    p.add_argument("--bai", type=Path, default=GOC / "bai" / "mau-thu-giong.md")
    a = p.parse_args()
    if a.mau and not a.mau.is_file():
        p.error(f"không thấy file {a.mau}")

    muc, _ = tach_muc(a.bai.read_text(encoding="utf-8"))
    bang = nap_phat_am(GOC / "phat_am.json")
    loi = "\n\n".join(sua_phat_am(d, bang) for m in muc for d in m.doan)

    tts = mo_may()
    thu = OUT / "thu-giong"
    thu.mkdir(parents=True, exist_ok=True)
    viec = [(g, {"voice": g}) for g in a.giong]
    if a.mau:
        viec.append((f"mau {a.mau.stem}", {"ref_audio": str(a.mau)}))
    for ten, chon in viec:
        t = time.time()
        tieng = tts.infer(loi, phoneme_dict=AM_NAM, **chon)
        mat = time.time() - t
        f = thu / f"{ten_file(ten)}.wav"
        tts.save(tieng, str(f))
        dai = len(tieng) / tts.sample_rate
        print(f"{ten}: {dai:.0f} giây tiếng, máy chạy {mat:.0f} giây -> {f}")


if __name__ == "__main__":
    main()
