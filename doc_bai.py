#!/usr/bin/env python3
"""Đọc một bài của Phúc thành mp3, mỗi mục (tiêu đề) một file.

Từng đoạn được lưu lại. Sửa bài rồi chạy lại thì chỉ đoạn đã sửa phải đọc lại.
"""
import argparse
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from giong import AM_NAM, GIONG_PHUC, GOC, OUT, dau_file, dau_van_tay, mo_may
from van_ban import nap_phat_am, sua_phat_am, tach_muc, ten_file

NGHI_GIUA_DOAN = 0.7   # giây


def doc(muc, thu: Path, chon: dict, khoa_giong: str, bang: dict,
        chi_muc: set[int], lam_lai: set[str], may=mo_may) -> list[Path]:
    manh = thu / "manh"
    manh.mkdir(parents=True, exist_ok=True)
    tts, xong = None, []
    for i, m in enumerate(muc, 1):
        if chi_muc and i not in chi_muc:
            continue
        khuc, t, moi, sr = [], time.time(), 0, 48_000
        for j, d in enumerate(m.doan, 1):
            loi = sua_phat_am(d, bang)
            f = manh / f"{dau_van_tay(khoa_giong, loi)}.wav"
            if not f.exists() or f"{i}.{j}" in lam_lai:
                tts = tts or may()
                tam = f.with_suffix(".tam.wav")   # tắt giữa chừng không để lại file hỏng
                tts.save(tts.infer(loi, phoneme_dict=AM_NAM, **chon), str(tam))
                tam.replace(f)
                moi += 1
            tieng, sr = sf.read(f, dtype="float32")
            if khuc:
                khuc.append(np.zeros(int(NGHI_GIUA_DOAN * sr), dtype="float32"))
            khuc.append(tieng)
        ca_muc = np.concatenate(khuc)
        ra = thu / f"{i:02d}-{ten_file(m.ten)}.mp3"
        sf.write(ra, ca_muc, sr)
        xong.append(ra)
        print(f"{i}. {m.ten}: {len(ca_muc) / sr / 60:.1f} phút, đọc mới {moi}/{len(m.doan)} đoạn, "
              f"máy chạy {time.time() - t:.0f} giây -> {ra}")
    return xong


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bai", type=Path, help="file .md hoặc .txt")
    p.add_argument("--giong", default=GIONG_PHUC, help=f"giọng có sẵn (mặc định: {GIONG_PHUC})")
    p.add_argument("--mau", type=Path, help="nhân bản từ file ghi âm 3-8 giây, thay cho --giong")
    p.add_argument("--xem", action="store_true", help="chỉ in lời sẽ đọc, không tạo tiếng")
    p.add_argument("--muc", type=int, nargs="+", default=[], help="chỉ làm các mục này, ví dụ: --muc 1 3")
    p.add_argument("--lam-lai", nargs="+", default=[], metavar="MỤC.ĐOẠN",
                   help="đọc lại đoạn nghe chưa được, ví dụ: --lam-lai 2.3")
    a = p.parse_args()
    if a.mau and not a.mau.is_file():
        p.error(f"không thấy file {a.mau}")

    muc, da_bo = tach_muc(a.bai.read_text(encoding="utf-8"))
    if not muc:
        p.error("bài không có đoạn lời nào để đọc")
    co = {f"{i}.{j}" for i, m in enumerate(muc, 1) for j in range(1, len(m.doan) + 1)}
    if sai := [x for x in a.lam_lai if x not in co]:
        p.error(f"không có đoạn {', '.join(sai)}; chạy --xem để coi số")
    if sai := [str(x) for x in a.muc if not 1 <= x <= len(muc)]:
        p.error(f"không có mục {', '.join(sai)}; bài có {len(muc)} mục")
    bang = nap_phat_am(GOC / "phat_am.json")

    if a.xem:
        for i, m in enumerate(muc, 1):
            print(f"\n== {i}. {m.ten}")
            for j, d in enumerate(m.doan, 1):
                print(f"[{i}.{j}] {sua_phat_am(d, bang)}")
        if da_bo:
            print("\n== Đã bỏ, không đọc:")
            print("\n".join(f"  {x}" for x in da_bo))
        return

    chi_muc = set(a.muc)
    if chi_muc:   # --lam-lai ngoài các mục đã chọn thì thêm mục đó vào
        chi_muc |= {int(x.split(".")[0]) for x in a.lam_lai}
    chon = {"ref_audio": str(a.mau)} if a.mau else {"voice": a.giong}
    khoa = f"mau:{dau_file(a.mau)}" if a.mau else f"giong:{a.giong}"
    ten_giong = f"mau-{ten_file(a.mau.stem)}" if a.mau else ten_file(a.giong)
    doc(muc, OUT / ten_file(a.bai.stem) / ten_giong, chon, khoa, bang, chi_muc, set(a.lam_lai))


if __name__ == "__main__":
    main()
