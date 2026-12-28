"""Sinh ban chay theo form JK_POINTS (JK_Teach v0.5.x) tu ban _jk.

Dung:  python3 -I tools/tao_ban_pts.py jamaguchi_cnc36_jk.txt jk_teach/JK_diem_xxx.json jamaguchi_cnc36_jk_pts.txt

- Bo khoi nap diem qua cong 18017 (14 nhom x 3 model), thay bang vung #JK_POINTS BEGIN/END
  dung dinh dang AddOn ghi (bien model = model_target; 1 LCLM1, 2 LM2, 3 THANH).
- Bo bang _Min/_Max go tay; tinh ngay sau vung diem: hop = [min(Wait,Point)-5, max(Wait,Point)+5] moi khop,
  rieng cho tung model (THANH khong con dung chung bang LCLM1).
- Ban nay co log. Ban chay that: tools/tao_ban_fast.py (giu nguyen vung JK_POINTS).
"""
import json
import re
import sys

MODELS = [(1, 'LCLM1'), (2, 'LM2'), (3, 'THANH')]
ENV_TOL = 5
ENVELOPES = [('LoadDaoToolC%d' % c, 'LoadDaoToolWaitC%d' % c) for c in (1, 3, 5)] + \
            [('UnLoadDaoToolC%d' % c, 'UnLoadDaoToolWaitC%d' % c) for c in (1, 3, 5)] + \
            [('P7Place', 'P7PlaceWait')]


def region(models):
    names = None
    for _, m in MODELS:
        n = sorted(models[m], key=lambda s: (s.lower(), s))
        if names is not None and n != names:
            sys.exit('model %s khac bo ten diem voi model truoc' % m)
        names = n
    out = ['        #JK_POINTS BEGIN',
           '#JK_Teach cap nhat vung nay. Co the sua tay cac so trong ngoac vuong.',
           'jkp_ok = 0']
    for k, (num, m) in enumerate(MODELS):
        out.append(('if' if k == 0 else 'elif') + '(model_target == %d):' % num)
        out.append('#JK_SET ' + m)
        for n in names:
            out.append('%s = [%s]' % (n, ','.join('%.4f' % v for v in models[m][n]['joint'])))
        out.append('jkp_ok = 1')
    out += ['end', 'if(jkp_ok == 0):', 'log_message(3,"JK_POINTS WRONG MODEL")', 'jkp_res = [0]',
            'jkp_chk = jkp_res[7]', 'end', 'while(jkp_ok == 0):', 'sleep(1)', 'end',
            '        #JK_POINTS END']
    return out


def envelope_code():
    out = ['        # [ENVELOPE] DI90 Home recognition boxes, computed from the points just loaded:',
           '        # box = [min(Wait,Point) - env_tol, max(Wait,Point) + env_tol] per joint. Do not hand-edit.']
    for pt, wait in ENVELOPES:
        for j in range(6):
            out += ['        env_a = %s[%d]' % (wait, j),
                    '        env_b = %s[%d]' % (pt, j),
                    '        if(env_a > env_b):',
                    '            env_a = %s[%d]' % (pt, j),
                    '            env_b = %s[%d]' % (wait, j),
                    '        end',
                    '        %s_Min[%d] = (env_a - env_tol)' % (pt, j),
                    '        %s_Max[%d] = (env_b + env_tol)' % (pt, j)]
    return out


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    text = open(sys.argv[1], 'rb').read().decode('utf-8')
    eol = '\r\n' if '\r\n' in text else '\n'
    src = text.split(eol)
    models = json.load(open(sys.argv[2]))['models']
    i0 = [i for i, x in enumerate(src) if x.strip() == 'if(model_loaded != model_target):']
    i1 = [i for i, x in enumerate(src) if x.strip() == 'model_loaded = model_target']
    if len(i0) != 1 or len(i1) != 1 or i1[0] <= i0[0]:
        sys.exit('khong tim thay khoi nap diem')
    out = src[:i0[0] + 1] + region(models) + envelope_code() + src[i1[0]:]
    res = []
    for x in out:
        s = x.strip()
        if re.match(r'^(LCLM1|LM2)\w+_(Min|Max) = \[', s):      # bang go tay: bo
            continue
        if s == 'jkt_group = 1':
            continue
        if s.startswith('# Initial values: every pair'):
            x = '# [ENVELOPE] The _Min/_Max boxes below are computed after the JK_POINTS zone (see [ENVELOPE]); nothing to recompute by hand.'
        x = re.sub(r'\b(?:LCLM1|LM2)((?:Un)?LoadDaoToolC[135])_(Min|Max)\b', r'\1_\2', x)
        x = re.sub(r'\bLCLM1P7Place_(Min|Max)\b', r'P7Place_\1', x)
        res.append(x)
        if s == 'model_target = 1' and not x.startswith(' '):
            res.append('env_tol = %d' % ENV_TOL)
            for pt, _ in ENVELOPES:
                res.append('%s_Min = [0,0,0,0,0,0]' % pt)
                res.append('%s_Max = [0,0,0,0,0,0]' % pt)
    body = eol.join(res)
    left = re.findall(r'\bjkt_\w+|\b(?:LCLM1|LM2)\w*_(?:Min|Max)\b', body)
    if left:
        sys.exit('con tham chieu cu: %s' % sorted(set(left))[:8])
    open(sys.argv[3], 'wb').write(body.encode('utf-8'))
    print(len(src), '->', len(res), 'dong')


if __name__ == '__main__':
    main()
