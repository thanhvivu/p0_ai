import openpyxl,re,collections,statistics as st
wb=openpyxl.load_workbook('System_Log.xlsx',read_only=True)
rows=list(wb.active.iter_rows(values_only=True))[1:]
rows.reverse()  # cu -> moi
ev=[]
for e,l,d,t in rows:
    m=re.match(r'TM (\S+(?: \S+)?) L(\d+) ([\d.]+)$',str(l))
    ev.append((t,str(l),m))
tm=[(t,m) for t,l,m in ev if m]
print('rows',len(rows),'TM',len(tm),'first TM',tm[0][0],'last',tm[-1][0])
first=[i for i,(t,l,m) in enumerate(ev) if 'BAN DO THOI GIAN' in l]
print('START markers',[ev[i][0] for i in first])
src=open('../jamaguchi_cnc36_jk.txt',newline='').read().split('\r\n')
out=[]
for t,m in tm:
    out.append((t[11:],m.group(1),int(m.group(2)),float(m.group(3))))
import sys
for t,lab,L,ms in out: print(t,f'{ms:9.0f}',lab,L)
print('=====')
import collections
cyc=[];cur=[]
for r in out:
    if r[1]=='SELECT' and r[2]==2007 and r[3]>5000 and cur: cyc.append(cur);cur=[]
    cur.append(r)
cyc.append(cur)
def cat(lab,L):
    if lab.startswith('MV'): return 'chuyen dong'
    if lab.startswith('WAIT_INPUT di16'): return 'ban giao DI17'
    if lab.startswith('WAIT'): return 'cho xac nhan CNC/PLC'
    if lab=='DI17_ON': return 'ban giao DI17'
    if lab=='CASE_DONE': return 'ban giao DI17'
    return 'chon process (SELECT)'
for n,c in enumerate(cyc):
    d=collections.Counter()
    for t,lab,L,ms in c:
        if lab=='SELECT' and ms>5000: continue
        d[cat(lab,L)]+=ms
    print('cycle',n,c[0][0],'-',c[-1][0],'tong',round(sum(d.values())/1000,1),'s',{k:round(v/1000,1) for k,v in d.items()})
# thong ke handshake
def stat(f,name):
    v=[ms for t,lab,L,ms in out if f(lab,L)]
    print(name,len(v),'tb',round(sum(v)/len(v)),'min',round(min(v)),'max',round(max(v)))
stat(lambda a,L:a=='DI17_ON','DI17_ON')
stat(lambda a,L:a=='CASE_DONE','CASE_DONE')
stat(lambda a,L:a=='WAIT_INPUT di16','WAIT di16')
stat(lambda a,L:a=='SELECT' and L in (2406,2410,2414,2418),'SELECT case P2/3/4')
stat(lambda a,L:a=='SELECT' and L in (2007,2002),'SELECT P1')
