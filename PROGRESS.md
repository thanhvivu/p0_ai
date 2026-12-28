# PROGRESS – JAKA cobot nạp phôi 6 máy CNC (cập nhật 2026-12-11)

Chi tiết kỹ thuật, kết quả test, checklist: `jaka_cnc/PHAN_TICH.md` (mục 1–25).
Branch: `claude/robot-cnc-code-analysis-ji9l5h`.

## Mục tiêu
- Robot JAKA (A5, A510003020) trên trục Axis1 phục vụ 6 CNC: lẻ 1/3/5 = công đoạn 1, chẵn 2/4/6 = công đoạn 2.
- Mở rộng script cũ (CNC1/2) sang CNC3..6, giữ logic đã chạy ở nhà máy. Phụ: chương trình "CNC1 + thả hàng",
  bit vùng làm việc cho PLC, rút gọn code.

## Kiến trúc
**Chương trình chính `jaka_cnc/jamaguchi_cnc36.txt`** (một script, không có hàm; `while(1)` quét 0,1 s):
- Header: khai báo điểm (góc khớp), cờ, reset DO. Vòng quét: AI3 → tốc độ; DI16 thoát Process; DI90 Home;
  chọn Process DI18..27 (P1..P10); trong Process: DI17 trả Case, chọn Case, thực thi Case, DO Case Comp.
- CNC: P2/P3/P4 dùng chung 4 Case (29 Load lẻ, 30 Unload lẻ, 31 Load chẵn, 32 Unload chẵn) với bộ điểm active
  `p_odd_*`/`p_even_*` chọn theo `cnc_pair` (P2→1, P3→2, P4→3; DI90 theo AI16 = số CNC 1..6).
- Home DI90: nhận diện điểm (TCP ±20 mm + khớp ±5° tính từ điểm), đoạn P7/P8 (mảng min/max), vùng nguy hiểm
  (công thức Base→usrfr_thanh) → MoveL về Load/Unload/Air Wait → cửa; dự phòng AI16 → hướng gần nhất → MoveJ Home.
  `home_route_door_done` = đã tới điểm an toàn (không phải đã ở Home); bước cuối luôn MoveJ `p_home_location`.
- Chuyển động: MoveL = `kine_forward(joint)` + `movl` (về đúng góc khớp với mọi tool/user frame);
  MoveJ tới điểm có offset = `kine_forward` + `pose_add` + `kine_inverse(ref, pose)` + `movj`.
**Bản gốc từ 2026-12-11 = `jamaguchi_cnc36.txt` (nội dung file `jamaguchi_1112.txt` của người dùng, CRLF).
Sửa trực tiếp trên file này.** `tools/build_cnc36.py` đã NGỪNG dùng (chạy lại sẽ ghi đè các chỉnh sửa của người dùng).
**Công cụ sinh file khác:**
- `drop/tao_drop.py` → `jamaguchi_cnc1_drop.txt` (+ sim). `zone/` (zone_monitor) đã NGỪNG dùng, xem dưới.
- `sim/tao_sim.py` → test Simulation 1/2/3. `syntax/`: test cú pháp, `real_frame_probe`, `real_tool_probe` (máy thật).
**Vùng làm việc (2026-12-11):** DO56 WorldZone CNC 1/3/5, DO57 WorldZone CNC 2/4/6, DO58 WorldZone Clean (phía Pick)
do bộ điều khiển JAKA tự bật theo vùng vẽ trong cấu hình → bỏ Sub-thread `check_workzone`/zone_monitor; script không ghi DO56–58.

## Thay đổi của người dùng trong bản 1112 (so với bản 2026-11-26)
- Teach lại Pick/PickWait, CNC1, CNC2, P8 daotool, P7 (J1 ≈ 159°); CNC3..6 đã có điểm thật, DoorC4/C6 riêng,
  DoorC3/C5 vẫn = DoorC1. Bỏ hẳn C1UnloadDown (biến, MoveL 0 mm, mã 16 Home).
- `cnc36_enabled` khóa P3/P4 (đang = 1). P8 đọc AI4 (1/3/5) chọn điểm đảo tool CNC1/3/5 (khác → CNC1).
- P7 vào/ra qua MoveJ DoorC2. Vào AirV1 = MoveJ blend 100; AirSwitchTool/AirC2 120 mm/s blend 100;
  MoveL Load trong chuck và rút lui Home 60 mm/s; MoveJ cửa và trung gian P8 blend 100.

## Một chương trình cho 2 model, chọn bằng AI18 (2026-12-11)
- Gộp `ref/LCLM1_jamaguchi_1112.txt` (model 1) và `ref/LM2_Dedicated_program_for_LM2_YMG.txt` (model 2) vào
  `jamaguchi_cnc36.txt`. Logic 2 file giống nhau; chỉ khác điểm. AI18 idx17 = PLC D5018: 1 = LM1&LC, 2 = LM2.
- Điểm theo model (khối "MODEL POINT SETS", tên `p_m1_*` / `p_m2_*`; teach lại ở đây): pick_true_axis, pick,
  load_m2_wait, load_c2, end_load_m2v1, c2_user_x_offset, load_daotool_wait/load, load_daotool_segment_min/max.
  **Máy lẻ 1/3/5 chỉ có 1 bộ điểm cho cả 2 model** (người dùng chốt 2026-12-11). Còn lại (Unload, Air, Door, P7,
  unload_daotool, Home, CNC3..6) dùng chung.
- **Offset Load (2026-12-11):** `p_c1..c6_user_x_offset` và `p_m1/p_m2_c2_user_x_offset` = [dX,dY,dZ,0,0,0] mm theo
  **usrfr_thanh**, 1 offset dời chung Wait/Load/EndLoad (+ rút lui Home) của máy đó. Code đổi sang Base ngay sau khối
  nạp bộ điểm ở Home và đầu Case (biến `off_u`, `off_bx/by/bz`). Hiện **tất cả = 0**. Gán phần tử `a[0] = biến`
  chưa test riêng → kiểm tra ở lần chạy thật đầu tiên.
- 2026-12-11 (Doc1): teach lại Load CNC1 (`p_c1_load_wait/_load/_load_end`, chung) và Load CNC2 model 1 (`p_m1_*`).
- Khối áp dụng model chạy ở đầu mỗi Case (trước khi nạp bộ điểm theo `cnc_pair`) và trong DI90 Home.
- Chặn: Home dùng model 1 + cảnh báo khi AI18 sai.
  Model 2 ở CNC4/CNC6 → chặn Load chẵn (31) khi `m2_c36_enabled = 0`; Load lẻ và Unload vẫn chạy.
  AI18 sai → chặn P1, Load chẵn (31), P8 (Load lẻ không phụ thuộc model).
- Bỏ AI4 ở P8 (theo người dùng) và các điểm P8 riêng CNC3/CNC5; bỏ bộ `p_c2_tron_*` (26/11).
- Script gộp lưu ở `tools/merge_models.py` (chỉ để tham khảo).

## Trạng thái điểm (2026-11-26, một phần đã thay bằng bản 1112 ở trên)
- Tool Load có 2 đầu: **tròn** (Load_Tron) cho Pick + CNC1/3/5; **vuông** (Load_vuong) cho CNC2/4/6 sau P8 đảo tool.
  Chung xi lanh DO60/DO61. TCP chỉ khác 6 mm theo Z tool → không dùng `set_tool_id` trong code.
- Đã cập nhật: pick/pickwait, C1Unload/Wait (**Down = Unload**), c1load/wait/end (tròn), CNC2 Load = bộ vuông,
  c2_unload/wait, unload_daotool, load_daotool/wait (vuông), **Home mới** [-45,56.711,106.885,194.140,-264.961,-45]
  (cả `p_process6_safe`). Giữ: Door, Air C1/C2, TG. Dự phòng: `p_c2_tron_load_*` (CNC2 đầu tròn, chọn model sau).
- P8: unload_daotool xuống/lên và load_daotool xuống/lên đều MoveL.
- CNC3..6 + cửa = PLACEHOLDER (chép CNC1 tròn / CNC2 vuông). Điểm thả (drop) `[-9.049,127.295,101.570,128.230,-234.974,129.924]`.

## Đang làm dở
- **4 mục của bản 1112 đã sửa (2026-12-11), chờ chạy thật:**
  1. DI90 ở đoạn P7 (mã 19): P7Wait → **DoorC2** → Home (giống đường ra của P7).
  2. Blend: `tol` 100 → 0 ở 13 lệnh đứng trước IO/chờ DI/cuối Case (AirV1, AirSwitchTool, AirC2, cửa DI16, cửa vào
     Process, DoorC2 khi ra P7). Giữ 100 ở DoorC2 khi vào P7 và trung gian P8 (lệnh sau là chuyển động).
  3. `speed_movel_chuck` (thay 60: Load/LoadEnd trong chuck, rút lui Home) = 30/50/60/60/60 và `speed_movel_air`
     (thay 120: AirSwitchTool, AirC2) = 40/65/90/105/120 theo 5 mức AI3.
  4. Vùng nguy hiểm Home: ngưỡng X = X của cửa đang dùng, tính lúc chạy bằng `kine_forward(p_odd_door/p_even_door)`
     + công thức Base→usrfr_thanh (đúng mọi cặp máy, cùng tool với vị trí thực). Y giữ hằng số CNC1/CNC2.
     Khối cũ 109 dòng → 26 dòng (`home_xu`, `home_yu`, `home_c1_x_limit`, `home_c2_x_limit`).
  Nhỏ còn lại: comment PLACEHOLDER còn sót; `p_air_c1v1_pose` thừa; Y vùng nguy hiểm vẫn đo bằng tool_thanh.
- `drop/jamaguchi_cnc1_drop.txt` vẫn sinh từ bản cnc36 cũ; `tao_drop.py` chạy được trên bản 1112 → sinh lại khi cần.
- **Test máy thật bản 2026-11-26** (AI3 ≤ 20): P1 Pick (đầu tròn), Unload/Load CNC1, P8 (3 đoạn MoveL mới),
  Load CNC2 đầu vuông, Unload CNC2, DI90 giữa đoạn P8 và tại C1Unload, các MoveJ với Home mới (J6 xoay 93,7°).
- Chạy thật drop program (`PHAN_TICH.md` mục 22).
- Người dùng vẽ WorldZone trên bộ điều khiển cho DO56/57/58; PLC đọc các DO này.

## Quyết định đã chốt (lý do)
- **Chỉ tạo file test Simulation khi người dùng yêu cầu**; hiện test trực tiếp robot thật.
- Hỏi người dùng tài liệu khi chưa chắc cú pháp/lệnh (không đoán); www.jaka.com không truy cập được từ cloud.
- Teach bằng góc khớp; không đổi tool/user frame trong code (thiết lập chung toàn robot).
- Thả hàng = file riêng, P7 (DI24/DI53) làm trigger; Home+100 Z bằng `pose_add`, có kiểm tra 99–101 mm.
- Chưa rút gọn cnc36 (đang chạy ổn); ước giảm ~400–500 dòng khi được đồng ý.
- DO56–58 = WorldZone của bộ điều khiển (không dùng script zone_monitor nữa).
- Kẹp chuck DO79/DI79 (lẻ), DO78/DI78 (chẵn) dùng chung, PLC chọn máy theo Process. P5/P6 đang bỏ qua (PLC).

## Cú pháp JAKA đã kiểm chứng
- Được: `&&`, `||`, `!=`, `if/elif/else/end`, `while`, chỉ số mảng là biến, `b[i] = a[i]`, gán nguyên mảng,
  **phép tính khi gán phải bọc ngoặc** `j = (j + 1)`. Không được: `!`, tính toán khi gán không ngoặc,
  `( )` trong chuỗi log, mảng viết trực tiếp làm tham số hàm, `di64 = 1` cho biến đọc DI, hàm tự định nghĩa.
- Lỗi cú pháp chỉ báo khi chạy tới dòng đó. `pose_add`: cộng XYZ, giữ hướng. `movl` rel_flag 0 / 1 user / 2 tool.

## Bug / rủi ro đã biết
- Lúc chạy chương trình user frame = 0 (probe) → công thức Base→usrfr_thanh đúng (kết luận "đổi hệ hai lần" đã hủy).
- **Tool lúc chạy ≠ tool_thanh** (probe: Pick lệch X > 100 mm) → vùng nguy hiểm Home (X đã sửa theo cửa, Y còn)
  lệch khoảng chiều dài tool theo X. Không ảnh hưởng chuyển động/drop.
- Home chưa nhận diện P1 Pick/PickWait (DI90 ở Pick → MoveJ sang cửa CNC qua nhánh AI16).
- Mảng `*_min/*_max` cũ (CNC1/2, cửa) còn khai báo nhưng không dùng; chỉ `p_load/unload_daotool_segment_*`,
  `p_process7_unload_segment_*` còn dùng (phải tính lại khi teach lại các điểm đó).
- Simulation (Zu5) khác robot thật → không dùng để kiểm ngưỡng tọa độ.

## Bước tiếp theo
1. Test máy thật bản 2026-11-26 (mục "Đang làm dở"), gửi log nếu lỗi.
2. Chạy thật drop program.
3. Vẽ WorldZone DO56/57/58 trên bộ điều khiển; PLC map DO56–58.
4. CNC3..6 đã teach (bản 1112) → test P3/P4 trên máy thật.
5. Khi được đồng ý: rút gọn cnc36; thêm nhận diện Pick cho Home.

## Đối chiếu skill jaka-syntax (2026-12-11)
- Gán scalar vào phần tử mảng (`p_even_user_x_offset[0] = off_bx`): skill ghi `door_j[0] = p_odd_door[0]` là [CODE] -> dạng hợp lệ.
- `kine_forward` trả pose theo tool + user frame đang active; `get_atl_tcp_pose` theo user frame active (frame 0 = Base) -> khớp giả định hiện tại.
- `tol`: manual chỉ nói tol>0 blend với đoạn sau; lệnh IO immed=1 tự ngắt blend. tol=0 trước IO/wait_input là cách an toàn, giữ nguyên.
- Rà cnc36: movj/movl đều 5 tham số (96 lệnh); không mảng literal trong tham số hàm; không `!`, `elseif`, nháy đơn; log không có ngoặc; DI đọc dùng index literal.
- Lệch nhẹ so skill: `set_digital_output(4,active_case,v,1)` (5 chỗ) dùng biến làm index ghi DO. Bản gốc ref/ (1112, LM2) cũng viết vậy và đã chạy -> KHÔNG sửa; chỉ đổi sang chuỗi `if` literal nếu firmware báo lỗi.
- Không có mâu thuẫn giữa skill và mục "Cú pháp đã kiểm chứng" trong CLAUDE.md.
- Test thật 2026-12-11 (người dùng báo): `p_m1_c2_user_x_offset = [1,0,0,0,0,0]` -> X trên usrfr_thanh tăng đúng 1 mm. Khối đổi offset usrfr_thanh -> Base ĐÚNG (checklist mục 3 đạt). Chưa kiểm: chạy lại khối Convert nhiều lần có xoay chồng không (mảng gán tham chiếu).

## 2026-12-11 offset CNC4 theo model
- Thêm `p_m1_c4_user_x_offset`, `p_m2_c4_user_x_offset` (= 0), nạp vào `p_c4_user_x_offset` cùng chỗ với CNC2 (4 vị trí chọn model). `p_m1_c2_user_x_offset = [-0.9,0,0,0,0,0]` theo người dùng. Khối if/end cân bằng, CRLF giữ nguyên. Chưa test thật.

## 2026-12-11 teach lại CNC4 Load
- Thay `p_c4_load_wait`, `p_c4_load`, `p_c4_load_end` bằng điểm LCLM1 vừa teach (Wait/Load/EndLoad C4). Offset CNC4 (`p_m1/p_m2_c4_user_x_offset`) = 0. Chưa teach lại Unload/Air/AirV1 CNC4. Chưa test thật; bộ CNC4 hiện là model 1, model 2 vẫn bị chặn.

## 2026-12-15 cập nhật điểm từ bản 1512 + Doc1 (model 1)
- Từ jamaguchi_1512 (chỉ đổi điểm, logic giống cnc36): `p_c1_load_end`, `p_c1_unload_wait`, `p_c1_unload`, `p_c3_load_wait/load/load_end`; Load CNC2 đưa vào `p_m1_load_m2_wait/load_c2/end_load_m2v1` (trong 1512 người dùng sửa nhầm biến gốc `p_load_*`, bị ghi đè lúc chạy; đã đồng bộ cả hai).
- Từ Doc1: `p_c3_unload_wait/unload`, `p_c4_load_wait/load/load_end`, `p_load_daotool(_wait)` + `p_m1_load_daotool(_wait)`, `p_unload_daotool(_wait)` (Doc1 thay giá trị của 1512).
- `p_unload_daotool*` dùng chung cả 2 model (không có bộ p_m2): teach LCLM1 nên model 2 cũng đi theo điểm này.
- Tính lại box Home: `p_m1_load_daotool_segment_min/max` (+ bản gốc), `p_unload_daotool_segment_min/max` theo quy tắc min/max(wait, điểm) -/+ 5 deg mỗi khớp.
- Chưa test thật. if/end cân bằng, CRLF giữ nguyên.

- Thêm bộ `p_m2_unload_daotool_wait/unload/segment_min/segment_max` (bản sao điểm model 1, để sẵn, CHƯA nối vào khối chọn model; code vẫn dùng `p_unload_daotool*` chung). Khi teach LM2: sửa giá trị, tính lại segment, rồi thêm gán trong 2 khối chọn model (và nhánh model 1).

- 2026-12-15: teach lại `p_c3_load_wait/load/load_end` (LCLM1 C3, model 1; thay giá trị từ bản 1512). Offset CNC3 = 0. Chưa test thật.

- 2026-12-15: teach lại `p_c4_load_wait/load/load_end` (LCLM1 C4 bộ mới, thay bộ Doc1). Offset CNC4 giữ 0. Chưa test thật.

- 2026-12-15: `p_c3_load_end` = [-132.439,136.222,46.812,175.509,-268.241,44.182] (teach lại LCLM1EndLoadC3, Y=642.200). Chưa test thật.

## 2026-12-17 điểm daotool theo cặp máy x model
- Lấy bản người dùng gửi (LCLM1 & LM2 One program for bot YMG; khác cnc36 chỉ ở p_m1_load_daotool(_wait) mới teach và vài dòng gốc p_load_m2_*) làm nền, bổ sung rồi lưu thành `jamaguchi_cnc36.txt`.
- Thêm 48 biến `p_m{1,2}_{c12,c34,c56}_{load,unload}_daotool{,_wait,_segment_min,_segment_max}` (khối "[DAOTOOL PAIR]" cạnh MODEL POINT SETS). Thay cho `p_m1/p_m2_load_daotool*` và `p_m2_unload_daotool*` (đã xóa).
- Chọn bằng khối "[DAOTOOL PAIR] select" (2 chỗ: Home sau khi chọn cnc_pair từ AI16; Case ngay sau khối model). P8 dùng `cnc_pair` của P2/P3/P4 gần nhất; AI18 sai -> bộ model 1. Hạn chế: P8 chạy khi chưa có P2/3/4 nào thì cnc_pair mặc định = 1.
- Giá trị ban đầu của cả 3 cặp = cùng một bộ (teach tại C3): hành vi không đổi cho tới khi teach lại từng cặp. Segment m1 tính lại theo điểm mới.
- Bản người dùng gửi còn sửa 3 dòng gốc `p_load_m2_wait/c2/end_load_m2v1` (dòng 149-153, J6 ~46.5 giống model 2): các dòng này bị ghi đè lúc chạy nên KHÔNG có tác dụng; chưa đưa vào `p_m1_*`/`p_m2_*`.

## 2026-12-17 teach daotool model 1 theo từng cặp (Doc1)
- c12 <- LCLM1LoadDaoToolWaitC1/LoadDaoToolC1 và `unload_daotool(_wait)` (không hậu tố, coi là CNC1-2); c34 <- ...C3; c56 <- C5LoadDaoTool(Wait)/C5UnLoadDaoTool(Wait). Segment tính lại theo quy tắc min/max(wait, điểm) -/+ 5 deg. `trunggianunload` trùng `p_trunggian_unload` hiện tại, không đổi.
- Chỉ model 1; bộ `p_m2_*` giữ bản sao cũ. Chưa test thật.

## 2026-12-18 CNC4 Load v3
- `p_c4_load_wait/load/load_end` = LCLM1WaitLoadC4/LoadC4/EndLoadC4 v3 (EndLoad Y=508.800, Wait->Load 54.5 mm, Load->End 3.0 mm). Offset CNC4 = 0. Chưa test thật. Đang chờ người dùng chốt quy tắc đổi tên điểm theo dạng LCLM1...C<n>.

## 2026-12-18 đổi tên toàn bộ biến điểm
- 158 biến điểm đổi sang `<Model><Hành động><Điểm>C<n>` (xem `jaka_cnc/DOI_TEN_DIEM.md`): LCLM1/LM2, bản chạy = `Cur…`, vùng Home = `_Min/_Max`; offset `p_cN_user_x_offset` giữ nguyên; `p_odd_*`/`p_even_*` (bí danh theo cặp) giữ nguyên. 702 chỗ thay, if/end cân bằng, không còn tên cũ, mọi tên mới đều đã khai báo. Điểm dùng chung 2 model cũng mang tiền tố LCLM1. Các tên cũ trong PROGRESS.md/PHAN_TICH.md/tools/*.py là lịch sử, không đổi. Chưa test thật.

- 2026-12-18: `LCLM1WaitLoadC2/LoadC2/EndLoadC2` teach lại (Wait->Load Y 73.4 mm, Load->End 2.0 mm); đồng bộ `CurWaitLoadC2/LoadC2/EndLoadC2`. `LM2*C2` giữ bản LM2 cũ. `p_m1_c2_user_x_offset` giữ -0.9 (chưa được xác nhận có về 0 không). Chưa test thật.

## 2026-12-18 teach C5/C6 + reset offset
- Cập nhật `LCLM1WaitLoad/Load/EndLoad C5, C6`, `LCLM1UnloadWait/Unload C5, C6`, và daotool model 1 cặp C5 (`LCLM1LoadDaoToolWaitC5/LoadDaoToolC5/UnLoadDaoToolWaitC5/UnLoadDaoToolC5`, segment tính lại). Tất cả offset (`p_cN_user_x_offset`, `p_m1/p_m2_c2/c4_user_x_offset`) = 0. Chưa test thật. CNC6 model 2 vẫn bị chặn.

## 2026-12-18 bỏ bớt biến điểm
- Xóa 30 vùng `_Min/_Max` khai báo nhưng không dùng (CNC1/2, cửa, HomeLocation, EndLoadV2, các Cur*C2). Còn lại 26: daotool theo cặp x model và `LCLM1P7Unload_Min/_Max`.
- Gộp cửa lẻ `LCLM1DoorC1/C3/C5` (giá trị giống hệt) thành 1 điểm `LCLM1DoorC135`; cửa chẵn C2/C4/C6 giữ riêng.
- Xóa khai báo literal của `CurPick`, `CurPickTrueAxis`, `CurLoadDaoTool(Wait)`, `CurUnLoadDaoTool(Wait)` và `_Min/_Max` của chúng: luôn được gán trong khối chọn model/cặp trước khi dùng (đã kiểm từng chỗ dùng). GIỮ `CurWaitLoadC2/LoadC2/EndLoadC2`: được đọc lúc khởi động và ở bước vào Process trước khi khối model chạy.
- Kiểm: if/end cân bằng (kiểm lại bằng cách tách dòng CRLF đúng; các lần kiểm cũ trong phiên dùng cách đọc sai nên chỉ có giá trị tham khảo), không có tên LCLM1/LM2/Cur nào dùng mà chưa gán. Chưa test thật.

## 2026-12-18 bỏ kiểm tra "đã ở Home" trong DI90
- Người dùng xác nhận robot tự nhận biết vị trí hiện tại đã đúng điểm Home chưa và tự xuất tín hiệu. Đã xóa trong chương trình: phép so sánh vị trí với `LCLM1HomeLocation` (match code 14) và nhánh xử lý "MATCH HOMELOCATION". Nếu robot đang ở Home, DI90 rơi vào nhánh "vị trí không rõ" -> `movj` về chính Home (không dịch chuyển) rồi bật DO16.
- Giữ nguyên: nhận diện các điểm CNC/cửa/daotool/P7 và đường rút (cần để rút khỏi chuck), `home_already_home` (chỉ tránh movj Home lần 2 ở nhánh vị trí không rõ), ghi DO16 cuối DI90 (chưa rõ tín hiệu tự động của robot có phải DO16 không).

- 2026-12-18: người dùng xác nhận khi robot đứng đúng điểm Home thì robot tự trả DO16. Đã xóa mọi lệnh ghi DO16 (idx 15) trong script: reset đầu chương trình, reset ở DI90, bật khi về Home (DI90 và thoát Process), tắt khi rời Home / bắt đầu Process. Không còn `set_digital_output(4,15,...)`. Chưa test thật: cần xem PLC vẫn nhận DO16 đúng lúc (đặc biệt sau DI16 thoát P2/3/4 và sau DI90).

- 2026-12-18: teach lại `LCLM1LoadC6`, `LCLM1EndLoadC6` (từ ảnh); `LCLM1WaitLoadC6` giữ nguyên (ảnh trùng giá trị cũ). Load->End Y 3.8 mm. Offset CNC6 = 0. Chưa test thật.

- 2026-12-18: teach lại `LCLM1WaitLoadC6` = [44.460,126.671,63.078,173.038,-271.439,45.159] (Cartesian cùng hướng với Load: Rx 93.856, Ry -45.070, Rz -91.951; Wait->Load Y 64.2 mm). Chưa test thật.

## 2026-12-18 đổi đường đi Process 7 (thả hàng)
- Điểm mới (từ ảnh): `LCLM1P7PlaceWait` = [-3.340,127.925,51.937,180.763,-249.089,134.417], `LCLM1P7Place` = [-3.337,133.602,70.700,156.323,-249.085,134.417] (Wait->Place thẳng xuống Z 617.2 -> 436.5, 180.7 mm, cùng hướng). Thay `LCLM1P7UnloadWait/Unload` (đã xóa) và `LCLM1P7Place_Min/_Max` (=min/max -/+ 5 deg).
- Case 52 (P7): `MoveJ DoorC2` (blend 100) -> `MoveJ HomeLocation` (tol 0, dừng hẳn) -> `MoveJ PlaceWait` -> `MoveL Place` (30 mm/s) -> xử lý DO65/DI65 như cũ -> rút ngược: `MoveL PlaceWait` -> `MoveJ HomeLocation` -> `MoveJ DoorC2` (tol 0).
- DI90 khi dừng giữa Place và PlaceWait (match code 19): `MoveL` lên PlaceWait rồi `MoveJ` Home (không qua DoorC2 nữa).
- Lưu ý: robot dừng hẳn tại Home 2 lần mỗi chu kỳ P7 nên robot tự xuất DO16 mỗi lần; vòng chờ DI65 vẫn không có giới hạn thời gian. Chưa test thật.

- 2026-12-18 (sửa lại P7 theo người dùng): KHÔNG qua Door nữa. Case 52: từ Home (Process trước kết thúc ở Home) `MoveJ` thẳng `LCLM1P7PlaceWait` -> `MoveL` `LCLM1P7Place` -> thả hàng -> `MoveL` lên PlaceWait -> `MoveJ` `LCLM1HomeLocation` (kết thúc tại Home). Đoạn Home route DI90 (giữa Place và PlaceWait) giữ nguyên: lên PlaceWait rồi Home. Robot chỉ dừng Home 1 lần/chu kỳ P7 (lúc về). Chưa test thật.

- 2026-12-24: thêm sub-agent `.claude/agents/so-sanh-code.md` (model Haiku, chỉ đọc) để so sánh hai bản chương trình JAKA và báo cáo độ lệch theo tên điểm.

- 2026-12-24: JK_Teach - làm bản thử `jaka_cnc/jamaguchi_cnc36_jk.txt` (file gốc không đổi) + `jaka_cnc/jk_teach/JK_diem_LCLM1_LM2_THANH.json`. 3 model LCLM1/LM2/THANH (AI18 = 1/2/3), mỗi model 70 điểm cùng tên không tiền tố; bỏ 90 dòng khai báo điểm và 2 khối gán theo model; đầu mỗi vòng `while(1)` đọc AI18 và nạp điểm qua JKM (14 lượt) khi model đổi, sau đó nạp lại khối `p_odd_*/p_even_*`. Đã kiểm tra: if/while/end 520/520, log không có `( ) ,`, mỗi điểm được gán đúng 1 lần từ jkt_res và không dùng trước khi gán. Chưa chạy trên robot/mô phỏng. `_Min/_Max` giữ nguyên tiền tố, để sau. Xem `jk_teach/README.md`.

- 2026-12-24: JK_Teach - cập nhật 16 điểm của model THANH (file người dùng update_THA_model.txt: EndLoadC3/C4/C5/C6, LoadC4/C6, WaitLoadC4/C6, daotool C3/C5), các điểm khác giữ LCLM1. LoadEndC5 trong file được hiểu là EndLoadC5; LoadC4 trùng tên lấy lần 2. Độ lệch so với LCLM1 tối đa 0.62 độ. Chỉ sửa file JSON import; chương trình không đổi. `_Min/_Max` daotool của THANH vẫn dùng của LCLM1.

- 2026-12-24: JK_Teach - thử trên robot thật (192.168.1.55): 3 model trả đủ 32 số; lỗi 0x0F2014 của jamaguchi_cnc36_jk.txt do câu `while(jkt_ok == 0): sleep(1) end` đặt TRONG vòng `while(jkt_group <= 14)` (ngoài vòng thì chạy được). Đã bỏ 3 dòng đó khỏi đoạn nạp; test_nap_14_nhom_khong_while.txt chạy đạt (ALL 14 GROUPS LOADED). Còn phải thử đường lỗi (jk_teach/test_thieu_model.txt): robot có dừng khi thiếu model không. Chương trình chính chưa chạy thử sau sửa. Skill/gói JK_Teach: đoạn nạp có `while(jkt_ok == 0)` trong vòng lặp sẽ lỗi trên tủ thật.

- 2026-12-24: JK_Teach - đường lỗi đã thử trên robot thật (test_thieu_model.txt): yêu cầu model không tồn tại thì dừng ở `jkt_chk = jkt_res[7]` với lỗi 0x0F2055 (Invalid array variable index), dòng sau không chạy. Vậy đoạn nạp của jamaguchi_cnc36_jk.txt dừng an toàn khi thiếu điểm. Chưa chạy chương trình chính jk trên robot.

- 2026-12-24: JK_Teach - cập nhật thêm 7 điểm model THANH từ file người dùng (Pick, EndLoadC1, LoadDaoToolC1, LoadDaoToolWaitC1, LoadC2, EndLoadC2, WaitLoadC2). LoadDaoTool/WaitLoadDaoTool không có hậu tố cặp máy trong file, được gán vào cặp C1 (giả định cùng quy ước trước). PickTrueAxis giữ như LCLM1. LoadDaoToolWaitC1 lệch LCLM1 tới 7.3 độ (J4), _Min/_Max C1 của THANH vẫn dùng của LCLM1.

- 2026-12-25: người dùng báo chương trình đã chạy đúng yêu cầu, không còn lỗi (chưa nói rõ file nào chạy: jamaguchi_cnc36_jk.txt hay bản khác; log lúc va chạm 2026-12-24 là bản có chuỗi PICKWAIT, không phải bản trong repo). Chưa có log chạy thật của jamaguchi_cnc36_jk.txt trong repo. Việc còn mở: _Min/_Max cho model THANH, đường thoát DI16 riêng cho P1/P7/P8, xác nhận cặp C1 cho daotool không hậu tố.

- 2026-12-25: Thêm `jaka_cnc/do_thoi_gian/` (kế hoạch đo thời gian các khâu, test 0 in số ra log, test chi phí sleep). Chưa chạy trên robot. Bước kế: người dùng chạy test 0 rồi tạo bản đo từ jamaguchi_cnc36_jk.txt.
- 2026-12-25: Người dùng chốt: dùng cú pháp manual V1.1 (App 1.7.2) khi tra jaka-syntax; ghi vào CLAUDE.md. Test in số ra log sửa theo V1.1 (thêm khối sprintf).
- 2026-12-25: Test 0 trên robot thật: sprintf va string_concat deu in duoc so; sleep 0.1 = 136 ms. Tao `do_thoi_gian/tao_ban_do.py` + `jamaguchi_cnc36_jk_do.txt` (173 moc thoi gian, can bang if/while 519:519). Chua chay tren robot; buoc ke: chay 2-3 chu trinh, gui log.
- 2026-12-25: Đo lần 1 trên robot thật (3 chu trình, 264 mốc TM): chu trình ~54 s; chuyển động 76 %, chờ DI xác nhận 11 %, chọn process 8 %, bàn giao DI17 5 %. Chi tiết `jaka_cnc/do_thoi_gian/KET_QUA_2026-12-25.md`. AI3 chưa ghi lại.
- 2026-12-25: AI3=90 lúc đo (bậc >80: movej_fast 240/720, movel_fast 1800/3500, movel_chuck 60/200, movel_air 120/200). Người dùng chốt GIỮ NGUYÊN tốc độ đoạn vào chuck và thổi khí. `jamaguchi_cnc36_jk.txt`: cuối vòng while(1) chỉ sleep(0.1) khi trạng thái quét không đổi (scan_sig = process*1000 + case*10 + case_completed); cân bằng 520:520; chưa chạy robot. Ước tính tiết kiệm ~1.5-2 s/chu trình. Việc chờ: test `do_thoi_gian/test_get_do.txt` (get_digital_output chưa dùng trên robot này) để rút 26 lệnh ghi DO ở khối thoát DI16; bản đo `_do` đã sinh lại.
- 2026-12-25: Test get_digital_output trên robot thật OK (trả 0.000000). Khối thoát DI16 trong `_jk`: 26 lệnh ghi DO về 0 đổi thành chỉ ghi khi DO đang ON (get_digital_output vào biến exit_do_chk). Cân bằng 546:546. Chưa chạy robot; ước tính tiết kiệm ~0.4 s mỗi lần thoát. Bản đo `_do` sinh lại.
- 2026-12-25 14:13: Va chạm 0x0F0034 khi P2C3 Load CNC2 (model 3 THANH): mâm cặp CNC2 còn phôi vì PLC bỏ Unload (người dùng xác nhận lỗi vận hành bên PLC), KHÔNG do code robot hay điểm teach. Hai thay đổi `_jk` (bỏ sleep cuối vòng khi trạng thái đổi, khối DI16 chỉ ghi DO đang ON) chưa bị loại trừ hoàn toàn nhưng không liên quan nguyên nhân này. Việc chờ: chạy lại đủ 1 chu trình đúng thứ tự để đo thời gian sau thay đổi.
- 2026-12-25 14:23: Đo lần 2 (PLC chạy đúng thứ tự): chu trình robot tự mất 54.4 s → 49.4 s (-4.9 s, ~9 %), chi tiết `do_thoi_gian/KET_QUA_2026-12-25.md`. Chuyển động còn ~39.8 s (76 %), chờ DI ~6.1 s. Đề xuất kế: tăng gia tốc 200 mm/s² các đoạn P8 vào dao (speed_movel) và MoveJ Home; chờ người dùng duyệt.
- 2026-12-25: Blend trong `_jk` (chưa chạy robot): P7PlaceWait tol 10; p7_place_wait_pose, p_unload_daotool_wait_pose, p_load_daotool_wait_pose tol 20; CurUnLoadDaoToolWait/CurLoadDaoToolWait tol 10→20; p_c1_load_pose và p_load_c2_pose (lùi khỏi chuck về wait) tol 5. HomeLocation, vào chuck, thổi khí, đường Home dự phòng giữ tol 0. Parameter robot (ảnh Maintenance): Joint Acc 5000, Cartesian Acc 25000, Joint Acc Limit 720, Posture Acc Limit 720, Position Acc Limit 3500; code đang đặt acc 720 và 3500 đúng bằng giới hạn. Bản đo `_do` sinh lại (81 mốc MV).
- 2026-12-25 14:34: Người dùng nâng Joint Acceleration Limit và Posture Acceleration Limit 720 → 1000 °/s² (Position Limit giữ 3500). `_jk`: mọi `speed_movej_fast,720,` (48 lệnh) đổi thành biến `acc_movej_fast = 1000` (khai báo trước while(1)). MoveL gia tốc 200 (speed_movel/chuck/air) chưa đổi, chờ người dùng duyệt bậc 1 và 2. Chưa chạy robot; cần đo lại và theo dõi va chạm ảo.
- 2026-12-25 14:36: Người dùng nâng Position Acceleration Limit 3500 → 5000 mm/s². `_jk`: 14 lệnh `speed_movel_fast,3500,` đổi thành biến `acc_movel_fast = 5000`. MoveL gia tốc 200 (movel/chuck/air) vẫn giữ, chờ duyệt. Chưa chạy robot.
- 2026-12-25 14:50: Đo lần 3 (blend + acc_movej_fast 1000 + acc_movel_fast 5000): chu trình 47.8 s (lần 1: 54.4 s, lần 2: 49.4 s), 3 chu trình liên tiếp ổn định, không va chạm. Còn: gia tốc 200 mm/s² nhóm speed_movel/chuck/air chờ duyệt. Chi tiết `do_thoi_gian/KET_QUA_2026-12-25.md`.
- 2026-12-25 14:5x: `_jk`: 6 lệnh `speed_movel,200,` (p_pick_pose, p_c1_unload_pose, p_unload_m2_pose, p7_place_pose, p_unload_daotool_pose, p_load_daotool_pose) đổi sang biến `acc_movel = 1500` mm/s². Đoạn chuck và thổi khí giữ gia tốc 200 (chờ duyệt mục 2). Chưa chạy robot.
- 2026-12-25 15:03: Đo lần 4 (acc_movel 1500 cho 6 đoạn MoveL 300 mm/s): chu trình robot tự mất 43.3 s (lần 1: 54.4 s, -20 %), chuyển động ~33.2 s, không lỗi/va chạm. 6 đoạn rút 0.7-1.1 s mỗi đoạn. Chi tiết `do_thoi_gian/KET_QUA_2026-12-25.md`. Còn: gia tốc 200 các đoạn chuck và thổi khí (mục 2, chờ duyệt).
- 2026-12-25 15:1x: `_jk`: toàn bộ 20 lệnh sleep(0.1)/sleep(0.05) (vòng quét chính và các vòng chờ DI xác nhận) đổi sang sleep(0.01) để robot thấy tín hiệu nhanh hơn (~50 ms thực). Cân bằng 546:546. Thêm `do_thoi_gian/test_chi_phi_lenh_robot.txt` (không chuyển động) đo chi phí log, ghi/đọc DO, string_concat, sleep, wait_input trên robot này. Chưa chạy robot.
- 2026-12-25 15:25: Đo chi phí lệnh trên robot thật: vòng while rỗng 15.3 ms, đọc DI/DO 1.1 ms, ghi DO 15.1 ms, log_message 12.1 ms, string_concat 14.9 ms, sleep(0.01) 31.7 ms (+vòng = 47 ms), sleep(0.1) 122 ms (+vòng = 137 ms), wait_input đã thỏa 12.6 ms. Một chu trình in ~244 log thường ≈ 2.9 s. Tạo `tools/tao_ban_fast.py` (sửa từ jks_strip_log.py của skill, giữ log mức 2-3) và `jamaguchi_cnc36_jk_fast.txt` (3170 dòng, 29 log còn lại, 352 lệnh điều khiển giữ nguyên, cân bằng 488:488). Chưa chạy robot.
- 2026-12-25: Người dùng chạy bản `jamaguchi_cnc36_jk_fast.txt` (không log, sleep 0.01, blend, acc MoveJ 1000, MoveL nhanh 5000, acc_movel 1500): thời gian mỗi máy CNC (từ lúc vào vùng máy đến lúc ra khỏi vùng) giảm từ 14 s xuống 10.7 s (-3.3 s, -23 %). Còn chờ duyệt mục 2: nâng gia tốc đoạn chuck và thổi khí (giữ tốc độ 60/120 mm/s).
- 2026-12-28: Phân tích syslog robot (13:06-14:00, file syslog.txt): 3 lần 'Collision by Servo 3' (13:44:59, 13:47:00, 13:50:10) đều CÙNG vị trí: cuối MoveJ về HomeLocation sau P1 (tc id 797, J2 59.3 độ, còn 2.6 độ tới Home), đang giảm tốc acc -1000 độ/s2, vận tốc 72.5 độ/s, TCP 558.4 mm/s (số y hệt mỗi lần = tái lập). Trước mỗi lần có cảnh báo servo 8001 (15 lần tổng, 12 lần không thành va chạm). Cùng vị trí với va chạm 2026-12-24 16:59 (acc 720). Nghi ngờ: gia tốc MoveJ 1000 + tải khi giữ phôi; chưa sửa code, chờ người dùng duyệt gia tốc riêng cho các đoạn về Home có phôi (dòng 803 và 2006 của _jk).
- 2026-12-28: Thêm `acc_movej_home = 720` (khai báo cạnh acc_movej_fast) và dùng cho 2 đoạn MoveJ về HomeLocation: khối thoát DI16 (dòng 805) và đường Home process (dòng 2008) trong `jamaguchi_cnc36_jk.txt`. Các đoạn MoveJ khác giữ 1000. Đã sinh lại `_jk_fast` và `_jk_do`; if/while 546:546, jks_check 0 lỗi. Chưa chạy trên robot. Chưa đổi các đoạn Home-recovery dòng 1937/2000 (vẫn 1000).
- 2026-12-28: Syslog (1 s độ phân giải): thời gian chuyển process đo từ DO: thoát DI16 (burst reset DO17...) -> DO17 ON median 10 s (6-16 s; P2 6-9 s, P3 12-16 s, P1 14-15 s, gồm chuyển động ra cửa/Home), DO17 ON -> process kế bắt đầu median 6 s (PLC dời trục), tổng median 15 s (8-21). Chu kỳ 3 cặp CNC (P1->P1) ổn định ~137 s. Nhận file bàn giao JK_Teach v0.5.3 (BAN_GIAO.md, zip) và bộ điểm thực tế `jaka_cnc/jk_teach/JK_diem_20261228_14h21.json` (3 model x 70 điểm): so với JK_diem_LCLM1_LM2_THANH.json thì LCLM1 đổi 14 điểm (<=0.5 độ: Pick, PickTrueAxis, LoadC3-6, WaitLoadC3-6, EndLoadC3-6), THANH TrungGianUnload teach riêng (khác LCLM1 tới 23 độ), THANH C4/C3 Load đổi J6 ~1.3 độ. `cnc36/jamaguchi_cnc36_jk_fast_GOC.txt` trong bàn giao = bản _jk_fast của repo trước khi thêm acc_movej_home (chỉ khác 3 dòng). `jamaguchi_cnc36_jk_points_THU.txt` = GOC với khối nạp socket (263 dòng) thay bằng vùng JK_POINTS (588-357 dòng) trong if(model_loaded != model_target); chưa tạo bản _jk_pts.
- 2026-12-28: Tạo bản chạy máy thật theo form JK_POINTS (JK_Teach v0.5.3): `tools/tao_ban_pts.py` (bỏ khối nạp socket 14 nhóm x 3 model, thêm vùng #JK_POINTS BEGIN/END sinh từ `jk_teach/JK_diem_20261228_14h21.json`, định dạng đã đối chiếu giống từng dòng với bản THU của AddOn; bỏ 13 bảng _Min/_Max gõ tay, thay bằng tính tự động ngay sau vùng điểm, kiểm chứng khớp bảng cũ 0.000 độ với bộ điểm cũ, cho cả 3 model) -> `jamaguchi_cnc36_jk_pts.txt` (có log, if/while 525:525, jks_check 0 lỗi) và `jamaguchi_cnc36_jk_pts_fast.txt` (không log, 3466 dòng, 351 lệnh điều khiển giữ nguyên, vùng điểm nguyên vẹn). `tools/tao_ban_fast.py` không xóa dòng trong vùng JK_POINTS. Bản này giữ acc_movej_home 720, blend, gia tốc đã làm. CHƯA chạy trên robot, chưa thử ghi Script bằng trang :18018/script trên máy mô phỏng. THANH: LoadDaoToolWaitC1 nằm ngoài hộp LCLM1 cũ (J3 12.4, J4 15.5 độ) nên trước đây DI90 không nhận ra đoạn đó; nay hộp tính riêng.
- 2026-12-28: Người dùng cho phép ghi Script trên tủ thật (bỏ khóa chỉ-máy-mô-phỏng). Tạo JK_Teach v0.5.4 từ mã nguồn v0.5.3: thêm khóa riêng `script_hosts` trong motion_config.json (đặt ["*"]), `motion.can_script()`, /ping trả thêm `script`; nhãn Máy mô phỏng/MÁY THẬT của chuyển động và các giới hạn jog giữ nguyên; vẫn chặn ghi khi chương trình đang chạy. Gói `JK_Teach_v0.5.4.tar.gz` gửi người dùng (không đưa vào repo, tài liệu riêng). Chưa cài, chưa thử trên tủ thật.
