# JK_Teach: bộ điểm theo model (bản thử, chưa chạy trên robot)

- `JK_diem_LCLM1_LM2_THANH.json`: file nạp cho trang teach (Nạp từ file). Có 3 model, mỗi model 70 điểm, **cùng tên, không tiền tố**.
  - `LCLM1` = model 1 (AI18 = 1), lấy từ các điểm `LCLM1…` của `jamaguchi_cnc36.txt` ngày 2026-12-24.
  - `LM2` = model 2 (AI18 = 2): 53 điểm giống LCLM1 + 17 điểm riêng `LM2…` (Pick, PickTrueAxis, WaitLoad/Load/EndLoad C2, daotool C1/C3/C5). Điểm C4/C6 là bản sao của LCLM1, CHƯA teach cho model 2; `m2_c36_enabled = 0` vẫn chặn.
  - `THANH` = model 3 (AI18 = 3), bản sao LCLM1; 16 điểm đã cập nhật từ file `update_THA_model.txt` ngày 2026-12-24 (EndLoadC3/C4/C5/C6, LoadC4/C6, WaitLoadC4/C6, daotool C3 và C5 Load/UnLoad/Wait). Các điểm còn lại giữ như LCLM1.
- `../jamaguchi_cnc36_jk.txt`: bản sao chương trình đọc AI18 ở đầu mỗi vòng quét, nạp 70 điểm của model đó qua `JKM,<model>,…` (14 lượt x 5 điểm) khi chạy lần đầu hoặc khi AI18 đổi. File gốc `jamaguchi_cnc36.txt` chưa đổi.
- Vẫn nằm trong file: offset, `_Min/_Max` (giữ tên `LCLM1…_Min/_Max`, `LM2…_Min/_Max`; model 3 dùng của LCLM1), `Cur…DaoTool*`, `p_odd_*`/`p_even_*`.
- Sau khi teach lại điểm daotool/P7 phải tính lại `_Min/_Max` (±5° quanh điểm và điểm Wait). Chưa tự động.
- AI18 khác 1..3: `model_head = 0` (chặn P1, P8, Load chẵn như cũ) nhưng vẫn dùng bộ LCLM1.
- Điểm teach lại chỉ có hiệu lực khi model đó được nạp lại (chạy lại chương trình hoặc AI18 đổi).
