# Phương pháp Entry — SMC / ICT

> Tài liệu thuần phần entry. Hai nhóm:
> - **Nhóm A — Entry Limit:** đặt lệnh chờ tại vùng giá (OB / FVG / EQ / vùng giá trị).
> - **Nhóm B — Entry Market:** vào lệnh sau khi xác nhận (CHoCH / sweep đảo chiều / BOS tiếp diễn).

---

## NHÓM A — ENTRY LIMIT (lệnh chờ tại vùng giá)

### A1. OB Sweep (Order Block kèm quét thanh khoản)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Order Block là nến đối chiều cuối cùng trước cú phá cấu trúc (BOS/CHoCH) — vùng các tổ chức tích lũy trước khi đẩy giá. Giá hồi lại OB sau quét thanh khoản là điểm vào theo hướng mới. |
| **Điều kiện** | (1) Khung HTF đã có BOS và giá chạm POI 4H; (2) OB thuận chiều lệnh: SHORT là nến tăng, LONG là nến giảm; (3) FVG đi kèm OB đủ rộng; (4) giá đã quét đỉnh/đáy tham chiếu; (5) sau quét có CHoCH kèm volume lớn; (6) chưa từng phản ứng FVG trước đó; (7) RR thực tế ≥ 3.5 và tổng điểm checklist ≥ 75. |
| **Cách vào** | Đặt lệnh chờ tại mép OB gần giá nhất: SHORT tại mép dưới OB, LONG tại mép trên OB. |
| **SL** | SHORT: trên đỉnh quét (sweep high) cộng thêm 0.2 ATR. LONG: dưới đáy quét (sweep low) trừ 0.2 ATR. |
| **TP** | Swing high/low thanh khoản đối diện gần nhất, chưa bị quét. SHORT lấy đáy dưới entry; LONG lấy đỉnh trên entry. |

---

### A2. FVG Imbalance Fill (Fair Value Gap)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | FVG là khoảng trống 3 nến do giá di chuyển quá nhanh, lệnh chưa khớp hết; giá có xu hướng quay về lấp vùng (mitigation). |
| **Điều kiện** | (1) Có khoảng FVG giữa nến `i` và nến `i+2`; (2) kích thước FVG ≥ 0.15 × ATR để đủ điều kiện ứng viên; (3) FVG ≥ 0.4 × ATR mới đạt điểm chất lượng tối đa; (4) xu hướng HTF thuận chiều; (5) vùng FVG chưa bị lấp hoàn toàn trước đó. |
| **Cách vào** | Lệnh chờ tại vùng FVG; có thể chia 2 phần: nửa tại mép FVG, nửa tại giữa FVG (50% khoảng gap) để tối ưu giá vào. |
| **SL** | Ngoài swing high/low gần nhất của cấu trúc, cộng/trừ 0.2 ATR để tránh bị quét nhiễu. |
| **TP** | Thanh khoản swing tiếp theo theo hướng lệnh; ưu tiên các đỉnh/đáy chưa bị thủng. |

---

### A3. EQH / EQL Sweep (Đỉnh bằng nhau / Đáy bằng nhau)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Hai đỉnh (EQH) hoặc hai đáy (EQL) gần bằng nhau hình thành vùng tích lũy, tập trung thanh khoản và stop lệnh; giá thường quét qua rồi đảo chiều. |
| **Điều kiện** | (1) Có ít nhất 2 swing cùng phía trong cửa sổ tham chiếu; (2) độ lệch giữa hai swing ≤ 0.16 × ATR (ngưỡng EQ); (3) giá quét vượt qua mức: SHORT khi nến gần nhất cao hơn mức EQH, LONG khi thấp hơn mức EQL; (4) ngay sau quét xuất hiện CHoCH ngược hướng; (5) nến phá CHoCH có volume ≥ 1.5 × trung bình 20 nến trước; (6) CHoCH xảy ra trong vòng 12 nến sau quét. |
| **Cách vào** | Sau khi quét và CHoCH xác nhận, đặt lệnh ngược hướng cú quét: SHORT sau EQH, LONG sau EQL. |
| **SL** | SHORT: trên đỉnh quét cao nhất + 0.2 ATR. LONG: dưới đáy quét thấp nhất − 0.2 ATR. |
| **TP** | Thanh khoản đối diện gần nhất chưa bị quét (đáy cho SHORT, đỉnh cho LONG). |

---

### A4. Discount / Premium Entry (Vùng giá trị theo khung lớn)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Chỉ mua ở vùng rẻ (discount, nửa dưới range 4H) và bán ở vùng đắt (premium, nửa trên range); tránh vào ngược vùng giá trị. |
| **Điều kiện** | (1) Có giá trị mid-range 4H = trung bình swing high và swing low gần nhất; (2) LONG khi entry nằm dưới mid-range; SHORT khi entry nằm trên mid-range; (3) kết hợp với A1/A2/A3 để không vào đơn thuần theo vị trí giá. |
| **Cách vào** | Dùng làm bộ lọc vị thế: chỉ chấp nhận OB/FVG nằm đúng discount cho LONG, đúng premium cho SHORT. |
| **SL** | Theo phương pháp gốc (A1/A2/A3); vị trí discount/premium không thay đổi cách đặt SL. |
| **TP** | Theo phương pháp gốc; mục tiêu hướng về vùng đối diện của range (LONG hướng premium, SHORT hướng discount). |

---

### A5. Breaker Block / Mitigation Block (tham khảo — chưa tích hợp trong code hiện tại)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Order Block cũ bị phá ngược trở thành kháng cự/hỗ trợ mới (breaker); giá hồi về chính block đó là cơ hội vào tiếp diễn theo hướng phá. |
| **Điều kiện** | (1) Block từng là OB hợp lệ; (2) giá phá BOS qua block; (3) giá hồi lại chạm đúng biên block; (4) có tín hiệu phản ứng (nến đẩy hoặc FVG) tại block. |
| **Cách vào** | Lệnh chờ tại biên breaker khi giá hồi về. |
| **SL** | Ngoài biên xa hơn của block cộng 0.2 ATR. |
| **TP** | Thanh khoản swing tiếp theo theo hướng trend. |

---

## NHÓM B — ENTRY MARKET (vào sau xác nhận)

### B1. CHoCH + FVG Reaction (vào tại nến phản ứng)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Chờ giá phá cấu trúc ngược chiều (CHoCH) rồi phản ứng tại FVG; chấp nhận giá vào kém hơn để đổi lấy xác nhận đã có lực đảo chiều. |
| **Điều kiện** | (1) Đã có sweep thanh khoản; (2) nến phá CHoCH đạt volume ≥ 1.5 × trung bình 20 nến trước; (3) CHoCH xảy ra trong ≤ 12 nến sau sweep; (4) nến sau đó chạm tới ít nhất 50% độ lớn FVG; (5) LONG: râu chạm vùng giữa FVG và đóng nến trên mép trên; SHORT: râu chạm vùng giữa và đóng dưới mép dưới; (6) nếu đóng ngược qua mép FVG thì coi là từ chối, không vào. |
| **Cách vào** | Khớp thị trường ngay tại giá đóng cửa của nến phản ứng hợp lệ. |
| **SL** | SHORT: max(đỉnh nến phản ứng, đỉnh quét) + 0.2 ATR. LONG: min(đáy nến phản ứng, đáy quét) − 0.2 ATR. |
| **TP** | Swing thanh khoản đối diện gần nhất chưa bị quét; ưu tiên mức gần entry để giữ RR ≥ 3.5. |

---

### B2. Liquidity Trap Entry (quét thanh khoản rồi đảo)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Giá quét qua đỉnh/đáy cũ để thu hút lệnh dừng rồi đảo tức thì; lệnh đặt ngược hướng cú quét đánh vào phần thanh lý bị bỏ. |
| **Điều kiện** | (1) SHORT: đỉnh quét cao hơn mức swing high tham chiếu; LONG: đáy quét thấp hơn mức swing low tham chiếu; (2) sau quét, giá không mở rộng theo hướng quét: SHORT giữ cao nhất sau quét không vượt đỉnh quét; LONG giữ thấp nhất không dưới đáy quét; (3) xuất hiện CHoCH qua swing đối diện trong ≤ 12 nến; (4) nến CHoCH đủ volume; (5) RR ≥ 3.5 và điểm ≥ 75. |
| **Cách vào** | Vào ngược hướng quét sau khi CHoCH đóng nến xác nhận; có thể chia thành 2 nhịp: một phần tại CHoCH, một phần khi giá hồi lại FVG/OB gần nhất. |
| **SL** | Ngay ngoài cực trị quét (cao nhất với SHORT, thấp nhất với LONG) + 0.2 ATR; không đặt SL quá xa vì bản chất trap là đảo nhanh. |
| **TP** | Đáy/đỉnh swing đối diện gần nhất; ưu tiên các mức đã từng là điểm xoay vòng trong cửa sổ 60 nến gần. |

---

### B3. BOS Continuation Entry (tiếp diễn theo phá cấu trúc thuận trend)

| Mục | Nội dung |
|---|---|
| **Ý tưởng** | Sau khi khung lớn phá cấu trúc thuận trend (BOS), giá hồi về OB/FVG thuận hướng rồi vào lệnh đi tiếp theo trend chính. |
| **Điều kiện** | (1) HTF có BOS xác nhận (giá đóng qua swing high tăng hoặc swing low giảm); (2) giá đã chạm POI 4H còn nguyên; (3) trên khung nhỏ hình thành OB thuận chiều trend; (4) kèm FVG đủ rộng và CHoCH nội bộ; (5) entry nằm đúng discount (LONG) hoặc premium (SHORT); (6) RR ≥ 3.5, điểm checklist ≥ 75. |
| **Cách vào** | Ưu tiên lệnh chờ tại OB/FVG (như A1/A2); nếu giá không hồi đủ sâu thì vào thị trường tại nến phản ứng CHoCH (như B1). |
| **SL** | Dưới protect low (LONG) hoặc trên protect high (SHORT) của nhịp hồi, cộng/trừ 0.2 ATR. |
| **TP** | Protect high/low kế tiếp theo hướng trend (thanh khoản mục tiêu của sóng tiếp diễn). |

---

## Thông số định lượng chung áp cho mọi entry

| Thông số | Giá trị | Vai trò |
|---|---|---|
| ATR | Trung bình True Range 14 nến | Đơn vị đo cho mọi ngưỡng rộng FVG, EQ, bù đắp SL |
| Ngưỡng EQH/EQL | 0.16 × ATR | Phân biệt hai swing có bằng nhau hay không |
| FVG ứng viên | ≥ 0.15 × ATR | Loại FVG quá nhỏ |
| FVG chất lượng cao | ≥ 0.4 × ATR | Điểm số tối đa nhóm LTF |
| Volume nến CHoCH | ≥ 1.5 × trung bình 20 nến trước | Xác nhận lực phá thật |
| Thời gian CHoCH sau sweep | ≤ 12 nến | Loại tín hiệu trễ, mất động lượng |
| Bù đắp SL | 0.2 × ATR | Tránh bị quét nhiễu sát mức swing |
| RR tối thiểu | 3.5 | Loại mọi setup không đủ tỷ lệ lời/rủi ro |
| Điểm checklist tối thiểu | 75 / 100 | Ngưỡng tổng hợp chất lượng setup |
| Cổng HTF bắt buộc | BOS = có; POI 4H đã chạm; xu hướng BULLISH/BEARISH | Không đủ thì không xét entry |

## Quy tắc ưu tiên chọn entry

1. Thị trường có trend rõ (BOS + POI chạm): ưu tiên **A1 → B1 → B3**.
2. Thị trường tích lũy, hai swing gần bằng nhau: ưu tiên **A3 (EQH/EQL sweep)** kết hợp **B2**.
3. Giá đang ở discount/premium thuận hướng: dùng **A4** làm bộ lọc cho A1/A2.
4. Không đủ RR 3.5 hoặc dưới 75 điểm: bỏ lệnh, không hạ tiêu chuẩn để có lệnh.