import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doc_bai import doc
from van_ban import sua_phat_am, tach_muc, ten_file

BAI = """# Ngày 1

*Pariser Platz, phía đông cổng.*

Rồi, thở cái đã\\! Nhìn **lên** nóc
cổng coi.

*(Dừng 5 giây.)*

| 9:00 | ga |

## Nguồn dữ kiện

- https://example.com

### Con

bỏ luôn

## Chia tay

- Đi [nghen](http://x.y).
"""


class MayGia:
    sample_rate = 48_000

    def __init__(self):
        self.da_doc = []

    def infer(self, loi, **chon):
        self.da_doc.append(loi)
        return np.full(4800, 0.1, dtype="float32")

    def save(self, tieng, f):
        sf.write(f, tieng, self.sample_rate)


def test_chi_con_loi_phuc():
    muc, bo = tach_muc(BAI)
    assert [(m.ten, m.doan) for m in muc] == [
        ("Ngày 1", ["Rồi, thở cái đã! Nhìn lên nóc cổng coi."]),
        ("Chia tay", ["Đi nghen."]),
    ]
    assert "*(Dừng 5 giây.)*" in bo and "bỏ luôn" in bo


def test_phat_am():
    bang = {"Brandenburg": "B", "Brandenburger Tor": "BT"}
    assert sua_phat_am("Brandenburger Tor, Brandenburg, Brandenburgs", bang) == "BT, B, Brandenburgs"
    assert ten_file("Đài tưởng niệm (1/1)") == "dai-tuong-niem-1-1"


def test_chi_doc_lai_doan_da_sua(tmp_path):
    muc, _ = tach_muc("# A\n\nmột\n\nhai\n\n# B\n\nba")
    may = MayGia()
    chay = lambda lai=(), chi=(): doc(muc, tmp_path, {}, "g", {}, set(chi), set(lai), lambda: may)
    ra = chay()
    assert may.da_doc == ["một", "hai", "ba"] and all(f.stat().st_size for f in ra)
    chay()
    assert len(may.da_doc) == 3
    muc[0].doan[1] = "hai sửa"
    chay()
    assert may.da_doc[3:] == ["hai sửa"]
    chay(lai=["2.1"], chi=[2])
    assert may.da_doc[4:] == ["ba"]
