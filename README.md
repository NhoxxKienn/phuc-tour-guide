# Giọng anh Phúc

Đọc bài của Phúc (hướng dẫn viên hư cấu) thành tiếng bằng [VieNeu-TTS v3 Turbo](https://github.com/pnnbao97/VieNeu-TTS), chạy ngay trên máy, không gửi chữ đi đâu.

## Cài (Mac, làm một lần)

Cần [uv](https://docs.astral.sh/uv/getting-started/installation/). Trong thư mục này:

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
```

Lần chạy đầu cần mạng để tải model từ Hugging Face.

## 1. Chọn giọng

```bash
uv run --no-project thu_giong.py
open out/thu-giong
```

Lệnh này đọc cùng một đoạn bằng bốn giọng nam miền Nam có sẵn:

| Giọng | Kiểu đọc ghi trong gói |
|---|---|
| Adam | tự nhiên (đang để mặc định) |
| Thái Sơn | kể chuyện |
| Đức Trí | đọc truyện |
| Minh Triết | tin tức |

Chọn xong thì sửa `GIONG_PHUC` trong `giong.py`.

Muốn thử một giọng riêng thì thêm `--mau ghi-am.wav`, một đoạn 3-8 giây. Chỉ dùng giọng của người đã đồng ý. Để file trong `giong-mau/` thì git không đưa nó lên repo.

## 2. Đọc cả bài

Bài trong Google Docs: File > Download > Markdown (.md).

```bash
uv run --no-project doc_bai.py bai.md --xem           # coi trước lời sẽ đọc và phần bị bỏ
uv run --no-project doc_bai.py bai.md --muc 1         # đọc thử mục 1
uv run --no-project doc_bai.py bai.md                 # đọc hết
uv run --no-project doc_bai.py bai.md --lam-lai 2.3   # đọc lại đoạn 3 của mục 2
```

Mỗi mục ra một file mp3 trong `out/<tên bài>/<giọng>/`. Sửa bài rồi chạy lại thì chỉ đoạn đã sửa phải đọc lại.

Không đọc: đoạn nằm trọn trong ngoặc hoặc in nghiêng, bảng, và các mục có tên bắt đầu bằng "Nguồn", "Tờ đi đường", "Điểm thay thế", "Chưa kiểm", "Ghi chú". Ghi chú viết như chữ thường vẫn bị đọc, nên coi `--xem` trước.

## Tên nước ngoài đọc sai

Thêm vào `phat_am.json`: bên trái là chữ trong bài, bên phải là cách viết cho máy đọc. Đoạn nào có chữ đó sẽ tự được đọc lại ở lần chạy sau.

## Kiểm tra code

```bash
uv run --no-project --with pytest pytest
```
