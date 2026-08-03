# Báo cáo: Kết nối các cầu XSMB — khi nhiều cầu trùng nhau thì tỉ lệ về ra sao?

**Dữ liệu:** 7.498 kỳ, 01/10/2005 → 21/07/2026 (`loc-bo-10-bt/data/xsmb.csv`)
**Cửa sổ backtest:** 7.381 ngày nguồn (2006-01-01 → 2026-07-20), chỉ tính cặp ngày liên tiếp
**Chạy lại:** `python3 analysis/xsmb/cau_overlap.py [đường-dẫn-xsmb.csv]`

## 1. Cách đo

Mỗi ngày nguồn D (chỉ dùng dữ liệu tới hết D), 6 cầu độc lập sinh ra tập số cho ngày D+1:

| Cầu | Nguồn định nghĩa | Số/ngày |
|---|---|---|
| CauCu, CauX, CauY | skill `xsmb-3-cau` | 3 mỗi cầu |
| Bo10 (hợp 10 Bộ Bất Tử) | skill `loc-bo-10-bt` | ~25 |
| Scoring V1+ (gan đẹp, top 10) | skill `xsmb-daily-cau` | 10 |
| Ghep (11.342 cặp vị trí: ⭐3 ngày + top 10) | skill `xsmb-daily-cau` | ~10 |

Một số được **k cầu cùng chọn** → đo tỉ lệ số đó nằm trong dàn lô ngày D+1.

- **Nền ngẫu nhiên p₀ = 0,2384** (dàn lô trung bình 23,84 số riêng biệt/ngày ÷ 100)
- **Lift** = tỉ lệ thực tế ÷ p₀. Lift 1,00 = không hơn gì bốc số ngẫu nhiên.
- **z** = độ lệch chuẩn so với nền. |z| < 2 = trong khoảng nhiễu.

> **Hai lỗi đã tránh:** (a) `BoTop3`/`BoDup2` là tập con của `Bo10` — nếu để chung sẽ tự cộng vote giả tạo, nên chỉ dùng 6 cầu không lồng nhau; (b) đo trên toàn lịch sử là in-sample với các cầu vốn được tìm ra từ chính lịch sử đó, nên mọi số liệu đều chia theo giai đoạn.

## 2. Từng cầu chạy riêng (Lift)

| Cầu | 2006–2015 | 2016–2020 | 2021–2023 | 2024–2026 | TOÀN BỘ |
|---|---|---|---|---|---|
| CauCu | 1,024 | 1,007 | 1,019 | 1,057 | 1,023 (z=+1,9) |
| CauX | 0,966 | 0,959 | 0,950 | 1,067 | 0,975 (z=−2,1) |
| CauY | 1,010 | 1,020 | 1,019 | 1,048 | 1,019 (z=+1,5) |
| Bo10 | 1,051 | 1,076 | 1,015 | 1,028 | 1,049 (z=+11,9) |
| Scoring V1+ | 1,002 | 1,008 | 1,011 | 1,005 | 1,005 (z=+0,7) |
| Ghép vị trí | 0,998 | 0,991 | 0,982 | 1,001 | 0,995 (z=−0,8) |

**Bo10 có z=+11,9 nhưng đó là in-sample.** 10 Bộ được tìm bằng cách quét chính lịch sử này, và lift suy giảm đúng kiểu overfit: 1,051 → 1,076 → **1,015 → 1,028**. Ở giai đoạn gần nhất nó gần như bằng nền.

## 3. Mức trùng k → tỉ lệ về

| k cầu trùng | 2006–2015 | 2016–2020 | 2021–2023 | 2024–2026 | TOÀN BỘ (lượt) |
|---|---|---|---|---|---|
| 1 | 1,017 | 1,017 | 1,024 | 1,012 | 1,017 (259.132) |
| 2 | 1,027 | 1,071 | 1,005 | 1,041 | 1,036 (60.863) |
| 3 | 1,067 | 1,025 | **0,805** | 1,057 | 1,018 (6.874) |
| 4 | 1,178 | 1,166 | 0,580 | 1,105 | 1,090 (454) |
| 5 | 1,397 | 0,000 | 0,841 | 1,399 | 0,953 (22) |

**Không có xu hướng ổn định.** Nếu "càng nhiều cầu trùng càng chắc" là thật, cột lift phải tăng đều theo k ở **mọi** giai đoạn. Thực tế giai đoạn 2021–2023 lift ở k=3 chỉ **0,805** (z=−3,44) — tức trùng 3 cầu lại **tệ hơn** bốc ngẫu nhiên. Đây là dấu hiệu điển hình của nhiễu, không phải quy luật.

Với k≥5 mẫu chỉ 22 lượt trong 20 năm → mọi con số ở đó vô nghĩa về mặt thống kê.

## 4. Riêng 3 cầu cố định Cũ / X / Y

| Giai đoạn | k=1 (lượt / tỉ lệ) | k=2 | k=3 | Lift k≥2 | z |
|---|---|---|---|---|---|
| 2006–2015 | 28.605 / 24,0% | 1.409 / 22,0% | 28 / 21,4% | 0,922 | −1,66 |
| 2016–2020 | 14.072 / 24,0% | 715 / 21,7% | 14 / 7,1% | 0,897 | −1,56 |
| 2021–2023 | 8.597 / 24,0% | 415 / 20,7% | 8 / 25,0% | 0,875 | −1,43 |
| **2024–2026** | 7.263 / 24,9% | 365 / **28,2%** | 2 / 50,0% | **1,190** | +2,03 |
| TOÀN BỘ | 58.537 / 24,1% | 2.904 / 22,5% | 52 / 19,2% | **0,942** | −1,76 |

Đây là kết quả đáng chú ý nhất và nó **ngược với kỳ vọng**: trên 20 năm, khi 2–3 cầu trong nhóm Cũ/X/Y cùng ra một số thì tỉ lệ về là **22,5% — thấp hơn nền 23,8%**. Ba giai đoạn đầu đều dưới 1,0 một cách nhất quán.

Chỉ riêng 2024–2026 vọt lên 1,190. Nhưng chính skill `xsmb-3-cau` ghi hiệu suất được đo in-sample trên 31 ngày 05/06–05/07/2026 (Cầu Y 94%) — tức 3 cầu này được chọn từ dữ liệu giai đoạn gần đây, nên lift cao ở đúng giai đoạn đó là hệ quả của cách chọn, không phải bằng chứng cầu mạnh.

## 5. Từng cặp cầu

| Cặp cầu | Lượt trùng | Tỉ lệ | Lift toàn bộ | z | Lift 2024–2026 |
|---|---|---|---|---|---|
| CauCu + Bo10 | 5.656 | 25,57% | 1,072 | +3,04 | 1,017 |
| Bo10 + Scoring | 18.014 | 25,40% | 1,065 | +4,91 | 1,028 |
| CauY + Bo10 | 6.569 | 25,30% | 1,061 | +2,77 | 1,071 |
| Bo10 + Ghép | 23.385 | 24,78% | 1,039 | +3,35 | 1,008 |
| CauX + Bo10 | 5.947 | 24,58% | 1,031 | +1,34 | 1,149 |
| … | | | | | |
| CauCu + CauX | 613 | 21,04% | 0,883 | −1,63 | 1,378 |
| CauX + CauY | 674 | 20,62% | 0,865 | −1,96 | 1,097 |

Kiểm định 15 cặp, |z| lớn nhất = 4,91, ngưỡng Bonferroni (α=0,05) = 2,94 → 3 cặp "vượt ngưỡng", **và cả 3 đều chứa Bo10** — tức đều thừa hưởng lỗi in-sample của Bo10. Cột cuối xác nhận: sang 2024–2026 chúng rơi về 1,02–1,07.

Các cặp có lift 2024–2026 cao (CauCu+CauX = 1,378) đều có mẫu rất nhỏ (67 lượt) → không kết luận được.

## 6. Ngưỡng hoà vốn

Trên dữ liệu 2021–2026: p₀ = 0,2380, nháy trung bình khi trúng = 1,1346.

| Giá lô | Kỳ vọng/điểm | Biên | Lift cần để hoà vốn |
|---|---|---|---|
| Chi 23.000đ – ăn 80.000đ | 21.600đ | **−6,1%** | **≥ 1,065** |
| Chi 22.000đ – ăn 80.000đ | 21.600đ | −1,8% | ≥ 1,019 |

Đây mới là con số quyết định: **cần lift ổn định ≥ ~1,065 mới hoà vốn**, mà không cấu hình trùng cầu nào giữ được mức đó qua cả 4 giai đoạn.

## 7. Kết luận

1. **Trùng cầu không làm tăng xác suất một cách đáng tin cậy.** Lift dao động 0,58–1,40 tuỳ giai đoạn quanh mức 1,0 — biến động do mẫu nhỏ, không phải tín hiệu.
2. **Nhóm Cũ/X/Y trùng nhau còn hơi tệ hơn nền** (0,942 trên 20 năm, âm ở 3/4 giai đoạn).
3. **Mọi con số "đẹp" đều truy ngược về in-sample:** Bo10 được mined trên chính lịch sử này, 3 cầu cố định được chọn từ giai đoạn 2026.
4. **Giá trị thật của việc gộp cầu là thu hẹp dàn, không phải tăng tỉ lệ.** k≥3 cho trung bình 4,2 số/ngày thay vì 100 — hữu ích để giới hạn số tiền chơi, nhưng mỗi số vẫn ~24%.
5. Mọi kỳ xổ số là độc lập; không có phương pháp nào ở trên vượt được biên nhà cái.

---
*Backtest trung thực, không rò rỉ dữ liệu tương lai (mỗi ngày D chỉ dùng dữ liệu ≤ D). Báo cáo chỉ mang tính thống kê mô tả, không phải gợi ý đánh bạc.*
