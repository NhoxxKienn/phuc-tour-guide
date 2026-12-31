"""Biến một bài của Phúc (Markdown hoặc chữ trơn) thành các mục chỉ còn lời nói."""
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

# Mục không phải lời Phúc: gặp thì bỏ cả mục, gồm các mục con.
MUC_BO = re.compile(r"^(nguồn|tờ đi đường|điểm thay thế|chưa kiểm|ghi chú)", re.I)


@dataclass
class Muc:
    ten: str
    doan: list[str] = field(default_factory=list)


def _bo_dinh_dang(s: str) -> str:
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)           # hình
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)       # link: giữ chữ
    s = re.sub(r"<?https?://[^\s>]+>?", "", s)
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!~|>])", r"\1", s)  # Google Docs xuất "\!"
    s = re.sub(r"\*+|`+|(?<!\w)_+|_+(?!\w)", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _la_chi_dan(s: str) -> bool:
    """Cả đoạn nằm trong ngoặc hoặc in nghiêng: chỉ dẫn, không phải lời nói."""
    if re.fullmatch(r"\*(?!\*)[^*]+\*|_[^_]+_", s):
        return True
    return bool(re.fullmatch(r"\([^()]*\)", _bo_dinh_dang(s)))


def tach_muc(noi_dung: str) -> tuple[list[Muc], list[str]]:
    """Trả về (các mục, các dòng đã bỏ) để người chạy soát lại phần bị bỏ."""
    muc, da_bo = [Muc("Mở đầu")], []
    cap_bo = None   # cấp tiêu đề của mục đang bị bỏ
    trong_code = False
    dong_cho: list[str] = []

    def chot():
        if not dong_cho:
            return
        s = " ".join(dong_cho)
        dong_cho.clear()
        if _la_chi_dan(s):
            da_bo.append(s)
        elif sach := _bo_dinh_dang(s):
            muc[-1].doan.append(sach)

    for dong in unicodedata.normalize("NFC", noi_dung).splitlines():
        d = dong.strip()
        if d.startswith("```"):
            chot()
            trong_code = not trong_code
            continue
        if trong_code:
            da_bo.append(d)
            continue
        if m := re.match(r"(#{1,6})\s+(.*)", d):
            chot()
            cap, ten = len(m[1]), _bo_dinh_dang(m[2])
            if cap_bo is not None and cap > cap_bo:
                da_bo.append(d)
                continue
            cap_bo = cap if MUC_BO.match(ten) else None
            if cap_bo is not None:
                da_bo.append(d)
            else:
                muc.append(Muc(ten))
            continue
        if cap_bo is not None:
            if d:
                da_bo.append(d)
            continue
        if not d or re.fullmatch(r"[-*_\s]{3,}", d):
            chot()
            continue
        if d.startswith("|"):
            chot()
            da_bo.append(d)
            continue
        if m := re.match(r"(?:[-*+]|\d+[.)])\s+(.*)", d):
            chot()
            d = m[1]
        dong_cho.append(d.lstrip("> "))
    chot()
    return [m for m in muc if m.doan], da_bo


def nap_phat_am(duong_dan: Path) -> dict[str, str]:
    return json.loads(duong_dan.read_text(encoding="utf-8")) if duong_dan.exists() else {}


def sua_phat_am(s: str, bang: dict[str, str]) -> str:
    """Thay tên nước ngoài bằng cách đọc. Tên dài đi trước, chỉ khớp trọn chữ."""
    if not bang:
        return s
    bang = {unicodedata.normalize("NFC", k): v for k, v in bang.items()}
    mau = "|".join(re.escape(k) for k in sorted(bang, key=len, reverse=True))
    return re.sub(rf"(?<!\w)(?:{mau})(?!\w)", lambda m: bang[m[0]], s)


def ten_file(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:50] or "muc"
