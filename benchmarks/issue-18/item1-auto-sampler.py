# Startet einen Befehl, misst Spitzen-RSS des ganzen Prozessbaums ab "READY" (Summe, MB).
import subprocess, sys, os, time, threading
def tree(pid):
    kids = {}
    for p in os.listdir('/proc'):
        if p.isdigit():
            try:
                with open(f'/proc/{p}/stat') as f: ppid = int(f.read().rsplit(')',1)[1].split()[1])
                kids.setdefault(ppid, []).append(int(p))
            except Exception: pass
    out, st = [], [pid]
    # PSOCK-Worker laufen ueber eine Shell und haengen danach an init: per cmdline dazunehmen
    for p in os.listdir('/proc'):
        if p.isdigit():
            try:
                with open(f'/proc/{p}/cmdline','rb') as f:
                    if b'workRSOCK' in f.read(): st.append(int(p))
            except Exception: pass
    while st:
        q = st.pop(); out.append(q); st.extend(kids.get(q, []))
    return out
def rss(p):
    try:
        with open(f'/proc/{p}/status') as f:
            for l in f:
                if l.startswith('VmRSS:'): return int(l.split()[1])
    except Exception: pass
    return 0
proc = subprocess.Popen(sys.argv[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
peak = [0]; on = [False]; done = [False]
def poll():
    while not done[0]:
        if on[0]:
            s = sum(rss(p) for p in tree(proc.pid)); peak[0] = max(peak[0], s)
        time.sleep(0.05)
th = threading.Thread(target=poll); th.start()
lines = []
for l in proc.stdout:
    if l.startswith('READY'): on[0] = True
    lines.append(l)
proc.wait(); done[0] = True; th.join()
wall = [l for l in lines if l.startswith('WALL')]
if not wall: sys.stdout.write(''.join(lines[-20:])); sys.exit(1)
print(wall[-1].strip(), f"RSSMB {peak[0]/1024:.0f}")
