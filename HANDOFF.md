# HANDOFF – 2026-12-11

Đọc kèm: `CLAUDE.md` (quy tắc, IO, cú pháp), `PROGRESS.md` (lịch sử, trạng thái chi tiết).
Branch `claude/robot-cnc-code-analysis-ji9l5h`, PR #1. File làm việc: `jaka_cnc/jamaguchi_cnc36.txt` (CRLF, sửa trực tiếp).

## Lý do mở phiên mới
Người dùng vừa tạo skill **`jaka-syntax`** (JAKA Script Manual V3.3.0) trên claude.ai; phiên cũ mở trước nên không
gọi được. Phiên mới phải gọi skill này trước mọi việc liên quan đến lệnh JAKA.

## Việc cần làm ngay (theo thứ tự)
1. **Gọi skill `jaka-syntax`**, đối chiếu 3 điểm chưa chắc (báo kết quả cho người dùng, sửa code nếu sai):
   - Gán biến đơn vào phần tử mảng: `p_even_user_x_offset[0] = off_bx` (khối "[OFFSET] Convert …" ở DI90 Home và
     đầu Case). Đã chạy được `b[i] = a[i]` nhưng dạng này chưa test.
   - `kine_forward` / `pose_add` trả/cộng tọa độ theo hệ nào (Base hay user frame đang bật). Code đang giả định:
     lúc chạy user frame = 0 → Base (theo probe máy thật), offset nhập theo usrfr_thanh được đổi sang Base.
   - Tham số `tol` của `movj`/`movl` khi lệnh kế tiếp KHÔNG phải chuyển động (IO, wait_input, cuối Case):
     code đang đặt `tol = 0` ở các chỗ đó, giữ 100 chỉ ở DoorC2 vào P7 và trung gian P8.
2. **Review toàn bộ `jamaguchi_cnc36.txt` theo skill** (movj/movl tham số, get/set IO Modbus, wait_input,
   get_analog_input, kine_*, pose_*, log_message). Ghi lệch chuẩn vào `PROGRESS.md`; hỏi người dùng trước khi
   sửa phần logic đang chạy ở nhà máy. Nếu skill mâu thuẫn mục "Cú pháp đã kiểm chứng" trong CLAUDE.md → báo người dùng.
3. Chờ kết quả chạy thật của người dùng (checklist bên dưới) và xử lý log lỗi.

## Trạng thái code (đã push, chưa chạy thật)
- Gộp LCLM1 + LM2 thành 1 chương trình, chọn model bằng AI18 (D5018: 1 = LM1&LC, 2 = LM2). Theo model:
  Pick/PickWait, Load CNC chẵn, P8 load_daotool (+ mảng đoạn), offset CNC2. Máy lẻ 1/3/5: 1 bộ điểm.
  AI18 sai → chặn P1, Load chẵn, P8. Model 2 ở CNC4/6 → chặn Load chẵn (`m2_c36_enabled = 0`). Bỏ AI4 ở P8.
- Sửa 4 điểm review bản 1112: Home từ P7 qua DoorC2; `tol` 100 → 0 trước IO; `speed_movel_chuck`/`speed_movel_air`
  theo AI3 (trần 60/120); vùng nguy hiểm Home lấy X từ cửa đang dùng (kine_forward), Y giữ hằng số.
- Điểm teach 2026-12-11 (Doc1): Load CNC1 (chung), Load CNC2 model 1.
- Offset Load nhập theo usrfr_thanh, hiện **tất cả = 0**.
- DO56/57/58 = WorldZone do bộ điều khiển tự bật; zone_monitor ngừng dùng.

## Checklist chạy thật (AI3 ≤ 20) – người dùng chưa báo kết quả
1. D5018 = 1: P1 → P2 Case 1..4 → P8. Robot dừng hẳn ở AirV1/AirSwitchTool trước khi khí bật; MoveL trong chuck 30 mm/s.
2. D5018 = 2: P1 → Load CNC1 (cùng điểm model 1) → P8 → Load CNC2 đầu tròn. D5018 = 0: P1 bị chặn, log "AI18 MODEL INVALID".
3. [ĐẠT 2026-12-11: +1 mm đúng] Khối đổi offset (offset = 0) không báo lỗi cú pháp; thử `p_m1_c2_user_x_offset = [1,0,0,0,0,0]` → tại LoadC2
   X trên màn hình usrfr_thanh tăng 1 mm.
4. DI16 thoát ở P2: robot đứng yên ở cửa rồi mới báo DO17.
5. DI90: tại P7Unload/P7Wait (phải qua DoorC2), giữa đoạn P8 (cả 2 model), giữa MoveL trong chuck CNC1/CNC2/CNC4
   (log "HOME DANGER SIDE", rút về đúng Wait).

## Còn mở (chưa làm)
- Teach điểm LM2 cho CNC4/6 → đặt `m2_c36_enabled = 1`. CNC3/5 cửa vẫn = DoorC1.
- Ngưỡng Y vùng nguy hiểm vẫn là số đo bằng tool_thanh. Comment PLACEHOLDER còn sót; biến `p_air_c1v1_pose` thừa.
- Chương trình thả hàng `drop/jamaguchi_cnc1_drop.txt` chưa sinh lại theo bản hiện tại.
- Rút gọn toàn bộ cnc36: chỉ khi người dùng đồng ý.
