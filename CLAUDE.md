# CLAUDE.md – JAKA cobot nạp phôi 6 máy CNC

Trạng thái công việc, lịch sử thay đổi, việc đang làm dở: `PROGRESS.md`. Phân tích chi tiết: `jaka_cnc/PHAN_TICH.md`.
Branch làm việc: `claude/robot-cnc-code-analysis-ji9l5h` (PR #1). Trả lời người dùng bằng tiếng Việt.
Phiên mới: đọc `HANDOFF.md` trước (việc cần làm ngay).

**BẮT BUỘC: luôn gọi skill `jaka-syntax` (JAKA Script Manual V3.3.0) trước khi lập kế hoạch, viết, sửa hoặc review
bất kỳ lệnh JAKA nào.** Skill là nguồn chuẩn; mục "Cú pháp đã kiểm chứng" bên dưới là kết quả test thực tế trên
bộ điều khiển này — nếu hai nguồn mâu thuẫn, báo người dùng, không tự chọn.

**Controller hiện tại là App 1.7.2: khi dùng `jaka-syntax` ưu tiên manual V1.1 (`references/manual-v1.1-app1.7.md`); lệnh chỉ có ở V3.3 (nhiều giá trị trả về, `function`, `execute_script`, `thread_create`...) có thể lỗi cú pháp.**

## Hệ thống
- Robot JAKA A5 (A510003020, IP 10.5.5.100) chạy trên trục Axis1 (PLC điều khiển) giữa 2 dãy CNC:
  lẻ 1/3/5 = công đoạn 1, chẵn 2/4/6 = công đoạn 2. P2/P3/P4 = cặp CNC1-2 / CNC3-4 / CNC5-6.
- Chu trình: P1 Pick → Unload/Load CNC lẻ → P8 đảo tool → Unload/Load CNC chẵn → P7 kiểm tra. P5/P6 PLC đang bỏ qua.
- 2 model phôi, PLC chọn qua **AI18 idx17 = D5018**: 1 = LM1&LC (1 đầu vuông + 1 đầu tròn), 2 = LM2 (2 đầu tròn).

## File
- **Chương trình chính: `jaka_cnc/jamaguchi_cnc36.txt`** (CRLF). Sửa TRỰC TIẾP file này, giữ CRLF.
  Điểm khác nhau theo model nằm trong khối "MODEL POINT SETS" (`p_m1_*`, `p_m2_*`).
  Theo model chỉ có: Pick/PickWait, Load CNC chẵn, P8 load_daotool. **Máy lẻ 1/3/5: 1 bộ điểm cho cả 2 model.**
  Offset Load từng máy: `p_cN_user_x_offset` (CNC2/CNC4 theo model: `p_m1/p_m2_c2/c4_user_x_offset`) = [dX,dY,dZ,0,0,0] mm
  theo usrfr_thanh, dời chung cả bộ Wait/Load/EndLoad; code tự đổi sang Base.
  **Tên điểm (đổi 2026-12-18)**: `<Model><Hành động><Điểm>C<n>` — Model = `LCLM1`/`LM2`, ví dụ `LCLM1WaitLoadC4`, `LCLM1UnloadC3`, `LM2LoadC2`, `LCLM1LoadDaoToolWaitC1`; bản đang chạy (chương trình tự nạp theo AI18/cặp máy) = tiền tố `Cur` (CurPick, CurLoadC2, CurLoadDaoTool...) — KHÔNG teach/sửa điểm `Cur`; vùng nhận diện Home = hậu tố `_Min`/`_Max`. Bảng đối chiếu tên cũ → mới: `jaka_cnc/DOI_TEN_DIEM.md`.
  Điểm daotool P8 theo model và cặp máy: `<LCLM1|LM2>{Load,UnLoad}DaoTool[Wait]C{1,3,5}` (C1 = cặp CNC1-2, C3 = CNC3-4, C5 = CNC5-6; chọn theo `cnc_pair` của P2/3/4 gần nhất).
- `jaka_cnc/jamaguchi_cnc36_jk.txt` + `jaka_cnc/jk_teach/`: bản THỬ nạp điểm từ AddOn JK_Teach theo AI18 (1 LCLM1, 2 LM2, 3 THANH), tên điểm không tiền tố; chưa thay bản chính. Xem `jk_teach/README.md`.
- **BẢN CHẠY MÁY THẬT (form đã thống nhất, JK_Teach v0.5.x): `jaka_cnc/jamaguchi_cnc36_jk_pts_fast.txt`** (không log). Điểm nằm trong vùng `#JK_POINTS BEGIN/END` (3 model x 70 điểm, biến model = `model_target`), không còn nạp qua cổng 18017: KHÔNG dùng form cũ (`_jk`, `_jk_fast`) cho máy thật nữa. Bản có log để xem lỗi: `jamaguchi_cnc36_jk_pts.txt`. Sinh: `python3 -I tools/tao_ban_pts.py jamaguchi_cnc36_jk.txt jk_teach/<bộ điểm>.json jamaguchi_cnc36_jk_pts.txt` rồi `python3 -I tools/tao_ban_fast.py jamaguchi_cnc36_jk_pts.txt jamaguchi_cnc36_jk_pts_fast.txt`. Sửa logic ở `_jk`, điểm cập nhật bằng JSON mới (hoặc trang :18018/script trên máy mô phỏng), rồi sinh lại cả hai. Hộp `_Min/_Max` (nhận diện Home DI90) tự tính sau vùng điểm: [min(Wait,Điểm)-5, max(Wait,Điểm)+5] mỗi khớp, riêng từng model.
  Bản chạy nhanh KHÔNG log: `jaka_cnc/jamaguchi_cnc36_jk_fast.txt`, sinh bằng `jaka_cnc/tools/tao_ban_fast.py jamaguchi_cnc36_jk.txt jamaguchi_cnc36_jk_fast.txt` (giữ log mức 2 và 3); KHÔNG sửa tay, sửa bản `_jk` rồi sinh lại. Đo thời gian: `jaka_cnc/do_thoi_gian/`.
- `jaka_cnc/ref/`: 2 chương trình gốc của người dùng (LCLM1 1112, LM2) để đối chiếu, không sửa.
- `jaka_cnc/tools/build_cnc36.py`, `tools/merge_models.py`: NGỪNG dùng, chỉ để tham khảo (chạy lại sẽ ghi đè).
- `jaka_cnc/drop/tao_drop.py` → chương trình thả hàng (sinh lại từ cnc36 khi cần).
- `jaka_cnc/zone/`: zone_monitor (Sub-thread ghi DO56–58) – **NGỪNG dùng**, xem mục IO.

## IO (Modbus type 4, chỉ số = số DO/DI/AI − 1)
- DI16 thoát Process, DI17 trả Case, DI90 Home, DI18..27 chọn P1..P10. DO16 Robot Home = robot TỰ xuất khi đứng đúng điểm Home; script KHÔNG ghi DO16 (idx 15).
- AI3 mức tốc độ, AI16 số CNC 1..6 (dự phòng chọn cửa khi Home), AI18 model.
- **DO56 = WorldZone CNC 1/3/5, DO57 = WorldZone CNC 2/4/6, DO58 = WorldZone Clean (phía Pick):**
  do **bộ điều khiển JAKA tự bật** theo vùng vẽ trong cấu hình (safety zone), báo PLC robot đang ở vùng nguy hiểm.
  Script KHÔNG được ghi DO56/DO57/DO58 (idx 55/56/57) và KHÔNG chạy `zone/zone_monitor.txt` song song.

## Quy tắc làm việc (người dùng đã chốt)
- Chỉ tạo file test Simulation khi người dùng yêu cầu; test trực tiếp trên robot thật.
- Chưa chắc cú pháp/lệnh JAKA → tra skill `jaka-syntax`; vẫn chưa rõ thì hỏi người dùng, không đoán.
- Teach bằng góc khớp; không đổi tool/user frame trong code (`set_tool_id`/`set_user_frame_id` là thiết lập toàn robot).
- Chưa rút gọn toàn bộ cnc36 khi chưa được đồng ý.
- Mỗi lần sửa: kiểm tra khối `if/while/end` cân bằng, log không có `( )`, biến gán trước khi dùng; cập nhật PROGRESS.md.

## Cú pháp JAKA đã kiểm chứng
- Được: `&&`, `||`, `!=`, `if/elif/else/end`, `while`, chỉ số mảng là biến, gán nguyên mảng,
  **phép tính khi gán phải bọc cả biểu thức trong ngoặc** `j = (j + 1)`.
- Không được: `!`; tính toán khi gán không ngoặc; `( )` trong chuỗi log; mảng viết trực tiếp làm tham số hàm;
  gán `di64 = 1` cho biến đọc DI; hàm tự định nghĩa. Lỗi cú pháp chỉ báo khi chạy tới dòng đó.
- MoveL = `kine_forward(joint)` + `movl(pose,0,v,a,tol)`; MoveJ có offset = `kine_forward` + `pose_add` +
  `kine_inverse(ref,pose)` + `movj`. Lúc chạy chương trình user frame = 0 (Base); đổi sang usrfr_thanh bằng công thức
  trong code. `tol` = 0 trước lệnh IO/chờ DI/cuối Case; blend chỉ khi lệnh kế tiếp là chuyển động.
