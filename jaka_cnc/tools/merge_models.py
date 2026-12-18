# One-off script used 2026-12-11 to merge ref/LCLM1_jamaguchi_1112.txt + ref/LM2_Dedicated_program_for_LM2_YMG.txt
# into jamaguchi_cnc36.txt (AI18 model selection). Record only: jamaguchi_cnc36.txt is now edited directly.
# usage: tr -d '\r' both inputs, then python merge_models.py lclm1.txt lm2.txt out.txt
import re,sys
base,lm2,out=sys.argv[1:4]
L=open(base).read().split('\n')
M2=open(lm2).read().split('\n')
def val(lines,name):
    for x in lines:
        m=re.match(r'^'+name+r'\s*=\s*(\[[^\]]*\])',x)
        if m: return m.group(1).replace(' ','')
    raise SystemExit('no '+name)
VARS=['p_pick_true_axis','p_pick','p_c1_load_wait','p_c1_load','p_c1_load_end','p_load_m2_wait','p_load_c2',
      'p_end_load_m2v1','p_c2_user_x_offset','p_load_daotool_wait','p_load_daotool',
      'p_load_daotool_segment_min','p_load_daotool_segment_max']
def short(v): return v[2:]
def idx(s,start=0,pred=None):
    for i in range(start,len(L)):
        if (pred(L[i]) if pred else L[i]==s): return i
    raise SystemExit('missing '+str(s))
def rm(i,j,check=None):
    del L[i:j]
# 0) title
assert L[0].startswith('# [LCLM1]')
L[0:3]=['# [LCLM1 + LM2] One program for both workpiece models, selected by PLC D5018 = AI18 (idx17):',
 '#   1 = LM1&LC (1 square + 1 round Load head) -> p_m1_* points; 2 = LM2 (2 round Load heads) -> p_m2_* points.',
 '# Points are taught with usrfr_thanh / tool_thanh. Only the points in the MODEL POINT SETS block differ per model.']
# 1) IO comment
i=idx('# DO16 idx15 = Robot Home'); L.insert(i+1,'# AI18 idx17 = Model from PLC D5018: 1 = LM1&LC (1 square + 1 round head), 2 = LM2 (2 round heads)')
# 2) remove AI4 header vars, add model vars
i=idx('# AI4 Modbus (index 3) selects the target CNC for Process 8 Change Tool:')
assert L[i+3]=='p8_target_cnc = 1'; del L[i:i+4]
i=idx('cnc36_enabled = 1')
L[i+1:i+1]=['# [MODEL] AI18 model: read at the start of every Case and at DI90 Home (0 = invalid).',
 'model_ai18 = 0','model_head = 1','model_block_load = 0',
 '# [MODEL] LM2 has no taught points for CNC3..CNC6 yet: 0 blocks model 2 Load on CNC3..CNC6 (Unload still runs).',
 'm2_c36_enabled = 0']
# 3) remove spare round CNC2 set (superseded by LM2 CNC2 Load set)
i=idx('',pred=lambda x:x.startswith('# ===== [CNC36] SPARE: CNC2 load points for the ROUND head'))
assert L[i+4].startswith('p_c2_tron_load_end'); del L[i:i+5]
# 4) remove CNC3/CNC5 P8 overrides (AI4 removed)
i=idx('# CNC3 override for Process 8 tool-change station.')
assert L[i+9].startswith('p_c5_load_daotool ='); del L[i:i+10]
# 5) model point sets after load_daotool segment max
i=idx('',pred=lambda x:x.startswith('p_load_daotool_segment_max = '))
blk=['# ===== [MODEL] MODEL POINT SETS (m1 = LM1&LC from program 1112, m2 = LM2 from LM2_Dedicated_program_for_LM2_YMG) =====',
     '# The shared names above (p_pick, p_c1_load, p_load_c2, p_load_daotool ...) are overwritten from these sets',
     '# by the AI18 block. Re-teach here, not in the shared names.']
for v in VARS: blk.append('p_m1_'+short(v)+' = '+val(L,v))
for v in VARS: blk.append('p_m2_'+short(v)+' = '+val(M2,v))
L[i+1:i+1]=blk
def apply_block(ind,home):
    b=['# [MODEL] AI18 idx17 = PLC D5018 selects the model point set.',
       'model_ai18 = get_analog_input(4,17)','model_head = 0',
       'if(model_ai18 >= 0.5):','    if(model_ai18 < 1.5):','        model_head = 1','    end','end',
       'if(model_ai18 >= 1.5):','    if(model_ai18 < 2.5):','        model_head = 2','    end','end',
       'if(model_head == 2):']
    b+=['    '+v+' = p_m2_'+short(v) for v in VARS]
    b+=['    log_message(1,"AI18 MODEL 2 LM2 POINT SET")','else:']
    b+=['    '+v+' = p_m1_'+short(v) for v in VARS]
    b+=['    if(model_head == 1):','        log_message(1,"AI18 MODEL 1 LM1 LC POINT SET")','    else:']
    if home:
        b+=['        log_message(2,"HOME AI18 MODEL INVALID - RECOGNITION USES MODEL 1 POINTS")']
    else:
        b+=['        log_message(2,"AI18 MODEL INVALID - PLC MUST SET D5018 TO 1 OR 2")',
            '        if(active_process == 1):','            case_motion_ok = 0',
            '            log_message(2,"P1 PICK BLOCKED - AI18 MODEL INVALID")','        end',
            '        if(active_process == 8):','            case_motion_ok = 0',
            '            log_message(2,"P8 CHANGE TOOL BLOCKED - AI18 MODEL INVALID")','        end']
    b+=['    end','end']
    return [' '*ind+x for x in b]
# 6) Home: before the AI16 -> cnc_pair selection
i=idx('                # [CNC36] Select the CNC point set for Home recognition from AI16.')
L[i:i]=apply_block(16,True)
# 7) Case start
i=idx('                            case_motion_ok = 1')
assert L[i+2]=='                            cnc_motion_case = 0'
L[i+3:i+3]=apply_block(28,False)
# 8) Load block after Case sel block (before AI16 warning)
i=idx('                                # [CNC36] Warning only: AI16 (CNC number from PLC) should belong to the active pair.')
assert L[i-1]=='                                end' and 'CNC5 CNC6' in L[i-2]
lb=['# [MODEL] Block Load odd/even when AI18 is invalid, or for model 2 on CNC3..CNC6 (no LM2 points yet).',
 'model_block_load = 0','if(cnc_motion_case == 29):','    model_block_load = 1','end',
 'if(cnc_motion_case == 31):','    model_block_load = 1','end',
 'if(model_block_load == 1):','    if(model_head == 0):','        cnc_motion_case = 0','        case_motion_ok = 0',
 '        log_message(2,"LOAD CNC BLOCKED - AI18 MODEL INVALID")','    end',
 '    if(model_head == 2):','        if(cnc_pair != 1):','            if(m2_c36_enabled == 0):',
 '                cnc_motion_case = 0','                case_motion_ok = 0',
 '                log_message(2,"LOAD CNC3-CNC6 BLOCKED - MODEL 2 LM2 POINTS NOT TAUGHT")',
 '            end','        end','    end','end']
L[i:i]=[' '*32+x for x in lb]
# 9) P1 guard
i=idx('                            if(active_process == 1):')
assert 'CURRENT P1 CASE1 RUN' in L[i+1]
L[i]='                            if(active_process == 1 && case_motion_ok == 1):'
# 10) P8: drop AI4 selection, keep case_motion_ok wrapper
i=idx('                                    # Read AI4 once when Process 8 starts.')
j=idx('                                    if(case_motion_ok == 1):',i)
k=idx('',j,lambda x:'log_message(1,"P8 AI4 CNC1 SELECTED")' in x)
assert L[k+1].strip()=='end'
L[j+1:k+2]=[]; del L[i:j]
for n in range(len(L)):
    L[n]=re.sub(r'\bp8_(unload_daotool_wait|unload_daotool|load_daotool_wait|load_daotool)\b',r'p_\1',L[n])
open(out,'w',newline='').write('\r\n'.join(L))
