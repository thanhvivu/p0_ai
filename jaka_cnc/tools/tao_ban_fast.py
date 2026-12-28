"""Ban sua tu jks_strip_log.py (skill jaka-kinh-nghiem): GIU log muc 2 va 3.
Sinh ban chay nhanh (khong log thuong) tu ban chinh JAKA Script.

    py -3 jks_strip_log.py chinh.txt fast.txt

Bo: lenh log_message, bien CHI phuc vu log, khoi if/else rong vi mat log.
Giu nguyen moi lenh khac. Truoc khi ghi file, doi chieu chuoi lenh dieu khien
(chuyen dong, ghi I/O, wait, sleep, frame) cua hai ban; lech thi dung, khong ghi.

Gia dinh: moi dong mot lenh, thut le deu, "end" cung cot voi "if"/"while".
Bien dung chung voi sub-thread hay chuong trinh khac: xem lai danh sach in ra.
"""
import re
import sys

STR = re.compile(r'"[^"]*"')
ID = re.compile(r'\b[A-Za-z_]\w*\b')
ASSIGN = re.compile(r'\s*([A-Za-z_]\w*)\s*=(?!=)\s*(.*)$')
CONTROL = re.compile(r'^(mov\w*|set_\w+|wait_\w+|sleep|pause|exit|execute_script|'
                     r'thread_\w+|socket_\w+|enable_\w+|disable_\w+|config_\w+|break|continue|return)\b')
# ham khong co tac dung phu: bo duoc khi khong ai dung ket qua
PURE = {'string_concat', 'sprintf', 'get_system_clock', 'round', 'abs', 'floor', 'ceil', 'get_length'}
SIMPLE_IF = re.compile(r'if\((\w+(?:\[\d+\])?)\s*(==|!=|<|>)\s*(-?[\w.]+)\):$')
INV = {'==': '!=', '!=': '=='}


def code_of(x):
    return STR.sub('""', x).split('#', 1)[0].strip()


def ind(x):
    return len(x) - len(x.lstrip(' '))


def usage(lines):
    """bien -> co lenh nao doc khong (khong tinh phep gan cho chinh no)."""
    assigned, read = set(), set()
    for x in lines:
        s = code_of(x)
        m = ASSIGN.match(s)
        if m:
            assigned.add(m.group(1))
            read |= {w for w in ID.findall(m.group(2)) if w != m.group(1)}
        else:
            read |= set(ID.findall(s))
    return assigned, read


def removable(rhs):
    return all(f in PURE for f in re.findall(r'\b([A-Za-z_]\w*)\s*\(', rhs))


def drop_empty(lines, notes):
    """Bo khoi if/else rong; dao dieu kien khi chi nhanh dau rong."""
    changed = True
    while changed:
        changed, i = False, 0
        while i < len(lines):
            t = code_of(lines[i])
            if (t.startswith('if(') and t.endswith(':')) or t == 'else:':
                j = i + 1
                while j < len(lines) and code_of(lines[j]) == '':
                    j += 1
                n = code_of(lines[j]) if j < len(lines) else ''
                if ind(lines[j]) == ind(lines[i]):
                    if n == 'end':
                        del lines[i:j if t == 'else:' else j + 1]
                        changed = True
                        continue
                    if n == 'else:' and t.startswith('if('):
                        m = SIMPLE_IF.match(t)
                        if m and m.group(2) in INV:
                            a, op, b = m.groups()
                            lines[i] = ' ' * ind(lines[i]) + f'if({a} {INV[op]} {b}):'
                            del lines[i + 1:j + 1]
                            changed = True
                            continue
                        # khong dao < > (can <= >=): giu nhanh rong bang lenh vo hai
                        notes.append(f'nhanh rong giu lai, sua tay: {t}')
                        lines[i + 1:j] = [' ' * (ind(lines[i]) + 4) + 'jks_noop = 0']
            i += 1


def control_seq(lines):
    return [code_of(x) for x in lines if CONTROL.match(code_of(x))]


def main():
    if len(sys.argv) != 3 or sys.argv[1] == sys.argv[2]:
        sys.exit(__doc__)
    text = open(sys.argv[1], 'rb').read().decode('utf-8')
    eol = '\r\n' if '\r\n' in text else '\n'
    src = text.split(eol)
    assigned0, read0 = usage(src)
    lines, notes = [], []
    for i, x in enumerate(src, 1):
        s = code_of(x)
        if 'log_message' in s and not re.match(r'^log_message\([23],', s):  # giu log muc 2 va 3 (canh bao/loi)
            if not re.match(r'^log_message\(.*\)$', s) or ';' in s:
                sys.exit(f'dong {i}: log_message di chung lenh khac, tach dong truoc: {s[:70]}')
            continue
        lines.append(x)
    dropped = set()
    while True:
        drop_empty(lines, notes)
        assigned, read = usage(lines)
        dead = {v for v in assigned if v not in read and v in read0}
        keep = []
        in_zone = False                       # vung #JK_POINTS BEGIN..END do AddOn quan ly: khong xoa dong nao
        for x in lines:
            if '#JK_POINTS BEGIN' in x:
                in_zone = True
            elif '#JK_POINTS END' in x:
                in_zone = False
            m = ASSIGN.match(code_of(x))
            if m and not in_zone and m.group(1) in dead and removable(m.group(2)):
                dropped.add(m.group(1))
                continue
            keep.append(x)
        if len(keep) == len(lines):
            break
        lines = keep
    if control_seq(src) != control_seq(lines):
        sys.exit('DUNG: chuoi lenh dieu khien hai ban khac nhau, khong ghi file')
    head = ['# BAN KHONG LOG - sinh tu dong bang jks_strip_log.py, KHONG SUA TAY.',
            '# Sua ban chinh roi sinh lai.', '#']
    open(sys.argv[2], 'wb').write(eol.join(head + lines).encode('utf-8'))
    print(f'{len(src)} -> {len(lines) + 3} dong; {len(control_seq(lines))} lenh dieu khien giu nguyen')
    print('bien da bo:', ', '.join(sorted(dropped)) or '-')
    for n in sorted(set(notes)):
        print('LUU Y', n)


if __name__ == '__main__':
    main()
