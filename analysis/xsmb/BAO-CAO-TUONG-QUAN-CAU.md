# Báo cáo: Tương quan giữa các cầu — "A xịt thì B trúng" có thật không?

**Khoảng khảo sát:** 11 ngày nguồn 10/07 → 20/07/2026 (đối chiếu KQ 11/07 → 21/07/2026)
**Cầu so sánh:** 14 cầu, mỗi cầu 3 số — Cầu Cũ, Cầu X, Cầu Y, Bộ 1…Bộ 10, Bộ Top3
**Chạy lại:** `python3 analysis/xsmb/cau_tuongquan.py [start] [end] [csv]`
**"Trúng" = ít nhất 1 trong 3 số vào dàn lô ngày hôm sau.**

## 1. Kết quả từng ngày

| Nguồn → Đích | CầuCũ | CầuX | CầuY | Bộ1 | Bộ2 | Bộ3 | Bộ4 | Bộ5 | Bộ6 | Bộ7 | Bộ8 | Bộ9 | Bộ10 | BộTop3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10→11/07 | ✅1 | ❌ | ✅2 | ✅1 | ✅1 | ✅1 | ✅1 | ❌ | ❌ | ✅2 | ❌ | ❌ | ❌ | ❌ |
| 11→12/07 | ✅2 | ✅2 | ✅1 | ❌ | ❌ | ✅1 | ✅1 | ❌ | ✅2 | ✅1 | ✅2 | ✅1 | ✅1 | ✅1 |
| 12→13/07 | ✅2 | ❌ | ✅2 | ❌ | ❌ | ✅1 | ✅1 | ✅2 | ✅2 | ❌ | ✅1 | ✅2 | ❌ | ✅2 |
| 13→14/07 | ✅1 | ✅1 | ✅1 | ❌ | ✅2 | ✅2 | ✅2 | ❌ | ✅1 | ❌ | ❌ | ❌ | ✅1 | ✅1 |
| 14→15/07 | ✅1 | ✅1 | ❌ | ✅1 | ✅1 | ❌ | ✅1 | ❌ | ✅1 | ✅1 | ✅1 | ❌ | ✅1 | ❌ |
| 15→16/07 | ✅1 | ✅1 | ❌ | ✅2 | ❌ | ❌ | ❌ | ❌ | ✅1 | ❌ | ❌ | ✅1 | ✅1 | ❌ |
| 16→17/07 | ❌ | ❌ | ❌ | ❌ | ✅2 | ✅2 | ✅1 | ❌ | ❌ | ✅1 | ✅2 | ✅1 | ✅1 | ✅1 |
| 17→18/07 | ✅1 | ❌ | ✅1 | ✅1 | ❌ | ❌ | ✅1 | ❌ | ❌ | ❌ | ❌ | ✅2 | ❌ | ❌ |
| 18→19/07 | ✅1 | ❌ | ❌ | ❌ | ❌ | ✅3 | ❌ | ✅1 | ❌ | ✅2 | ❌ | ✅1 | ✅2 | ✅2 |
| 19→20/07 | ✅1 | ❌ | ✅1 | ❌ | ❌ | ❌ | ❌ | ✅1 | ❌ | ✅1 | ✅1 | ✅1 | ✅1 | ❌ |
| 20→21/07 | ✅1 | ✅1 | ✅2 | ❌ | ✅1 | ✅1 | ✅1 | ❌ | ❌ | ✅1 | ✅1 | ❌ | ✅1 | ✅2 |

*(Ba số cụ thể của từng cầu từng ngày: chạy script, mục 1.)*

## 2. Tổng kết 11 ngày

| Cầu | Ngày trúng | Tỉ lệ ngày | Con trúng /33 | Tỉ lệ con | Tỉ lệ ngày trên 20 năm |
|---|---|---|---|---|---|
| CầuCũ | 10/11 | **91%** | 12 | 36,4% | 53,92% |
| CầuY | 7/11 | 64% | 10 | 30,3% | 56,29% |
| Bộ3 | 7/11 | 64% | 11 | 33,3% | 58,92% |
| Bộ4 | 8/11 | 73% | 9 | 27,3% | 59,37% |
| Bộ10 | 8/11 | 73% | 9 | 27,3% | 58,94% |
| Bộ7, Bộ9 | 7/11 | 64% | 9 | 27,3% | ~58,9% |
| BộTop3 | 6/11 | 55% | 9 | 27,3% | 60,40% |
| Bộ8 | 6/11 | 55% | 8 | 24,2% | 58,91% |
| CầuX, Bộ2, Bộ6 | 5/11 | 45% | 6–7 | 18–21% | 54–59% |
| Bộ1 | 4/11 | 36% | 5 | 15,2% | 56,43% |
| Bộ5 | 3/11 | 27% | 4 | 12,1% | 59,04% |

Cầu Cũ 91% trong 11 ngày so với 53,92% trên 20 năm — chênh lệch này nằm gọn trong dao động của mẫu 11 ngày. Riêng Cầu Cũ đạt ≥10/11 ngày chỉ có xác suất 1,2%, nhưng vì ta soi **14 cầu cùng lúc**, khả năng có ít nhất một cầu bất kỳ đạt mức đó là **27,9%** (mô phỏng 200.000 lần với đúng tỉ lệ nền của từng cầu). Cứ 4 lần soi 11 ngày thì hơn 1 lần sẽ có một cầu "thần thánh" như vậy.

## 3. Ma trận tương quan trong 11 ngày

Hệ số phi: **âm = bù nhau** (A xịt thì B trúng), **dương = cùng nhịp**, 0 = độc lập.

| Cặp cầu | Cùng ✅ | A✅B❌ | A❌B✅ | Cùng ❌ | phi |
|---|---|---|---|---|---|
| Bộ1 + BộTop3 | 0 | 4 | 6 | 1 | **−0,828** |
| Bộ2 + Bộ9 | 1 | 4 | 6 | 0 | **−0,828** |
| Bộ1 + Bộ3 | 1 | 3 | 6 | 1 | −0,607 |
| CầuX + Bộ5 | 0 | 5 | 3 | 3 | −0,559 |
| Bộ2 + Bộ5 | 0 | 5 | 3 | 3 | −0,559 |
| Bộ4 + Bộ5 | 1 | 7 | 2 | 1 | −0,542 |
| … | | | | | |
| CầuX + Bộ6 | 4 | 1 | 1 | 5 | +0,633 |
| Bộ3 + BộTop3 | 6 | 1 | 0 | 4 | **+0,828** |

Cặp "bù nhau" đẹp nhất: **Bộ1 + BộTop3** — 10/11 ngày đúng một trong hai cầu trúng, chưa ngày nào cùng trúng. **Bộ2 + Bộ9** cũng vậy: 10/11 ngày lệch pha.

### Riêng 3 cầu chính

| Cặp | Cùng ✅ | A✅B❌ | A❌B✅ | Cùng ❌ | phi |
|---|---|---|---|---|---|
| CầuCũ + CầuX | 5 | 5 | 0 | 1 | +0,289 |
| CầuCũ + CầuY | 7 | 3 | 0 | 1 | +0,418 |
| CầuX + CầuY | 3 | 2 | 4 | 2 | −0,069 |

Cả 3 cầu cùng xịt: **1/11 ngày** (16→17/07). Cả 3 cùng trúng: **3/11 ngày**.
Đáng chú ý: Cầu Cũ chưa ngày nào xịt mà X hoặc Y trúng — nhưng đó chỉ vì Cầu Cũ xịt có 1 ngày duy nhất.

## 4. Nhưng 11 ngày thì |phi| bao nhiêu mới là bất thường?

Mô phỏng 20.000 lần với 14 cầu **hoàn toàn ngẫu nhiên, độc lập**, p = 0,58, 11 ngày:

| Chỉ số của cặp "đẹp nhất" tìm được | Giá trị |
|---|---|
| |phi| trung vị | **0,607** |
| |phi| ngưỡng 95% | **0,828** |
| |phi| ngưỡng 99% | 1,000 |

**Số quan sát được là ±0,828 — đúng bằng ngưỡng 95%.** Nghĩa là: nếu 14 cầu của ông hoàn toàn vô nghĩa và độc lập, thì cứ 20 lần lấy 11 ngày bất kỳ sẽ có 1 lần tìm được cặp "bù nhau" mạnh y hệt Bộ1+BộTop3. Và một nửa số lần sẽ tìm được cặp mạnh cỡ 0,607 — tức mạnh hơn 6 trong 8 cặp trong bảng trên.

Đây là bẫy kinh điển: soi 91 cặp trên 11 ngày thì **chắc chắn** tìm được vài cặp trông như quy luật.

## 5. Kiểm lại chính các cặp đó trên 7.381 ngày

| Cặp cầu | phi (11 ngày) | phi (20 năm) | z | Vượt Bonferroni? |
|---|---|---|---|---|
| Bộ1 + BộTop3 | −0,828 | **+0,155** | +13,32 | CÓ — nhưng **ngược dấu** |
| Bộ2 + Bộ9 | −0,828 | +0,021 | +1,77 | không |
| Bộ1 + Bộ3 | −0,607 | +0,011 | +0,90 | không |
| CầuX + Bộ5 | −0,559 | −0,011 | −0,91 | không |
| Bộ2 + Bộ5 | −0,559 | +0,008 | +0,66 | không |
| Bộ4 + Bộ5 | −0,542 | −0,010 | −0,88 | không |
| CầuY + Bộ10 | −0,463 | −0,006 | −0,51 | không |
| CầuCũ + CầuY | +0,418 | +0,041 | +3,56 | CÓ |
| CầuX + Bộ6 | +0,633 | +0,038 | +3,25 | không |
| Bộ3 + BộTop3 | +0,828 | +0,160 | +13,70 | CÓ |

Cặp "bù nhau" mạnh nhất trong 11 ngày (Bộ1 + BộTop3, phi = −0,828) hoá ra trên 20 năm lại **cùng nhịp** (phi = +0,155). Quy luật quan sát được không những yếu — nó đảo dấu.

**12/91 cặp vượt ngưỡng Bonferroni (|z| > 3,46), nhưng 11 trong số đó chứa BộTop3** — mà BộTop3 chính là các giá trị trùng lặp nhiều nhất **rút ra từ 10 Bộ**, nên nó tương quan với từng Bộ là chuyện cơ học, không phải phát hiện.

Cặp thứ 12 là **CầuCũ + CầuY (phi = +0,041)**, cũng có lời giải cơ học: Cầu Cũ có 2 cặp dùng chữ số `ĐB-p4` làm hàng chục, Cầu Y cũng có 1 cặp dùng `ĐB-p4` làm hàng chục → hai cầu luôn chia sẻ chung một chữ số. Và phi = 0,041 là mức tương quan gần như không tồn tại trên thực tế.

## 6. Thử ghép 2 cầu (6 số) trên 20 năm

Nếu 2 cầu thật sự bù nhau, tỉ lệ ngày "ít nhất 1 con về" khi gộp phải **cao hơn** mức tính theo giả định độc lập.

| Cặp cầu | Cầu A | Cầu B | Gộp thực tế | Nếu độc lập | Chênh |
|---|---|---|---|---|---|
| Bộ5 + Bộ9 | 59,0% | 58,9% | 83,70% | 83,16% | **+0,54 đ.p** |
| CầuX + Bộ9 | 54,4% | 58,9% | 81,63% | 81,25% | +0,37 đ.p |
| Bộ6 + Bộ8 | 59,0% | 58,9% | 83,54% | 83,16% | +0,37 đ.p |
| CầuCũ + BộTop3 | 53,9% | 60,4% | 82,05% | 81,75% | +0,30 đ.p |
| Bộ9 + BộTop3 | 58,9% | 60,4% | 79,76% | 83,72% | −3,96 đ.p |

Cặp bù nhau tốt nhất trong 91 cặp chỉ hơn mức độc lập **0,54 điểm phần trăm** — chi phí gấp đôi (6 số thay vì 3) mà lợi ích gần bằng 0. Các cặp âm mạnh đều là cặp chứa BộTop3, tức trùng số một cách cơ học.

## 7. Kết luận

1. **Trong 11 ngày 10–20/07, có tìm được các cặp "bù nhau" trông rất đẹp** — Bộ1+BộTop3 và Bộ2+Bộ9 đều lệch pha 10/11 ngày.
2. **Nhưng mô phỏng cho thấy đó chính xác là mức mà ngẫu nhiên thuần tuý tạo ra**: 14 cầu vô nghĩa soi trên 11 ngày, một nửa số lần vẫn cho cặp mạnh cỡ 0,607, và 5% số lần cho cặp mạnh 0,828 — đúng bằng cái ta thấy.
3. **Soi lại trên 7.381 ngày, cặp đó đảo dấu** (−0,828 → +0,155). Không cặp nào có tương quan thật vượt được ngoài các cặp có lời giải cơ học (dùng chung vị trí chữ số).
4. **Ghép 2 cầu không mua thêm được gì**: lợi ích tối đa +0,54 đ.p so với giả định độc lập, trong khi số tiền chơi tăng gấp đôi.
5. Muốn kết luận một cặp cầu thật sự bù nhau ở mức phi = 0,3 (power 80%): cần **87 ngày** nếu chỉ theo dõi đúng 1 cặp đã chọn trước, hoặc **206 ngày** nếu quét cả 91 cặp rồi mới chọn cặp đẹp nhất. 11 ngày là quá ít cho cả hai.

---
*Backtest trung thực, không rò rỉ dữ liệu tương lai. Thống kê mô tả, không phải gợi ý đánh bạc.*
