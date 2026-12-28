# Sinh ban DO THOI GIAN tu ../jamaguchi_cnc36_jk.txt (khong doi logic, chi chen moc). Cu phap V1.1.
# Chay: python3 tao_ban_do.py   -> jamaguchi_cnc36_jk_do.txt (CRLF)
import re, os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, '..', 'jamaguchi_cnc36_jk.txt'), newline='').read().replace('\r\n', '\n').split('\n')

def mark(ind, label):
    p = ' ' * ind
    return [p + 'tm_now = get_system_clock()',
            p + 'tm_dt = (tm_now - tm_prev)',
            p + 'tm_s = string_concat("TM ' + label + ' ",tm_dt)',
            p + 'log_message(1,tm_s)',
            p + 'tm_prev = get_system_clock()']

out = []
n_mv = n_wait = n_sel = 0
i = 0
pending_end = {}   # dong index (0-based) cua 'end' -> label
# tim 'end' tuong ung cho while(diNN == 0)
for k, l in enumerate(src):
    m = re.match(r'^(\s*)while\((di\d+) == 0\):\s*$', l)
    if m:
        ind = len(m.group(1))
        j = k + 1
        while j < len(src) and not (len(src[j]) - len(src[j].lstrip()) == ind and src[j].strip() == 'end'):
            j += 1
        pending_end[j] = 'WAIT %s L%d' % (m.group(2), k + 1)

for k, l in enumerate(src):
    out.append(l)
    ind = len(l) - len(l.lstrip())
    s = l.strip()
    if k in pending_end:
        out += mark(ind, pending_end[k]); n_wait += 1
        continue
    m = re.match(r'^mov([jl])\(([A-Za-z0-9_]+),0,[^,]+,[^,]+,(\d+)\)$', s)
    if m:
        if m.group(3) == '0':      # tol>0 giu nguyen de khong ngat blend
            out += mark(ind, 'MV%s %s L%d' % (m.group(1).upper(), m.group(2), k + 1)); n_mv += 1
        continue
    m = re.match(r'^wait_input\(4,(\d+),(\d),0\)$', s)
    if m:
        out += mark(ind, 'WAIT_INPUT di%s L%d' % (m.group(1), k + 1)); n_wait += 1
        continue
    if s.startswith('log_message(1,"') and ('HOLD UNTIL DI17 ON' in s or 'DI17 ON RETURN TO PROCESS SCAN' in s
                                            or re.match(r'log_message\(1,"DI\d+ ON (ENTER|P\d)', s)):
        tag = 'DI17_ON' if 'DI17 ON RETURN' in s else ('CASE_DONE' if 'HOLD UNTIL' in s else 'SELECT')
        out += mark(ind, '%s L%d' % (tag, k + 1)); n_sel += 1

# khoi tao bien do ngay truoc while(1) dau tien
txt = '\n'.join(out)
init = 'tm_prev = get_system_clock()\ntm_now = tm_prev\ntm_dt = 0\ntm_s = ""\nlog_message(1,"TM START BAN DO THOI GIAN")\n'
idx = txt.index('\nwhile(1):')
txt = txt[:idx + 1] + init + txt[idx + 1:]
open(os.path.join(here, 'jamaguchi_cnc36_jk_do.txt'), 'w', newline='').write(txt.replace('\n', '\r\n'))
print('MV', n_mv, 'WAIT', n_wait, 'SELECT/DONE', n_sel)
