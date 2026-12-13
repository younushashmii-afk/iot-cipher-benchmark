import argparse,csv,os,time,tracemalloc,statistics,subprocess,sys
from compact_crypto import *

def bench(cls, size, rounds, power_mw):
    key=bytes(range(10)) if cls is Present80 else bytes(range(16)); c=cls(key); msg=bytes((i*17)&255 for i in range(size))
    nonce=b'0123' if c.block_size==8 else b'01234567'
    for _ in range(10): ctr_crypt(c,msg,nonce)
    tracemalloc.start(); t0=time.perf_counter()
    for _ in range(rounds): ctr_crypt(c,msg,nonce)
    elapsed=time.perf_counter()-t0; _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    blocks=(size+c.block_size-1)//c.block_size*rounds
    # Flash proxy is source byte count; useful when comparing the same Python
    # build, but not a substitute for an MCU compiler map file.
    flash=os.path.getsize(__file__)+os.path.getsize('compact_crypto.py')
    return [cls.name,size,rounds,elapsed*1e6/rounds,elapsed*1e6/blocks,peak,flash,elapsed*power_mw/1000]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--rounds',type=int,default=200); ap.add_argument('--message-bytes',type=int,default=32); ap.add_argument('--power-mw',type=float,default=250); ap.add_argument('--output',default='results'); a=ap.parse_args()
    os.makedirs(a.output,exist_ok=True); rows=[]
    for cls in (LED64,LED128,Present80,AES128): rows.append(bench(cls,a.message_bytes,a.rounds,a.power_mw))
    fields=['cipher','message_bytes','rounds','us_per_message','us_per_block','peak_python_ram_bytes','flash_source_proxy_bytes','estimated_energy_mj']
    with open(os.path.join(a.output,'benchmark.csv'),'w',newline='') as f:
        w=csv.writer(f); w.writerow(fields); w.writerows(rows)
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        names=[r[0] for r in rows];
        fig,ax=plt.subplots(1,2,figsize=(10,4)); ax[0].bar(names,[r[4] for r in rows]); ax[0].set_ylabel('microseconds / block'); ax[0].tick_params(axis='x',rotation=30)
        ax[1].bar(names,[r[7] for r in rows]); ax[1].set_ylabel('estimated mJ / run'); ax[1].tick_params(axis='x',rotation=30); fig.tight_layout(); fig.savefig(os.path.join(a.output,'benchmark.png'),dpi=160)
    except Exception as e: print('chart skipped:',e)
    with open(os.path.join(a.output,'report.md'),'w') as f:
        f.write('# Benchmark report\n\n')
        f.write('Simulator: Python on the current Raspberry-Pi-compatible Linux host. Power input: %.1f mW (estimate). Peak RAM is Python allocation, and flash is a source-size proxy; replace these with MCU map/current measurements on hardware.\n\n'%a.power_mw)
        f.write('| Cipher | us/message | us/block | peak RAM (B) | flash proxy (B) | energy estimate (mJ) |\n|---|---:|---:|---:|---:|---:|\n')
        for r in rows: f.write('| %s | %.2f | %.2f | %d | %d | %.4f |\n'%(r[0],r[3],r[4],r[5],r[6],r[7]))
    print('wrote',os.path.join(a.output,'benchmark.csv'),'and benchmark.png')
if __name__=='__main__': main()
