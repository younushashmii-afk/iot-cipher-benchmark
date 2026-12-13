import argparse,json,os,time
from compact_crypto import *

def packet(cipher_name, seq, temperature, key):
    c=CIPHERS[cipher_name](key); nonce=(b'LEDNODE'+seq.to_bytes(1,'big'))[:c.block_size//2]
    plain=json.dumps({'node':'LED-01','seq':seq,'temp_c':round(temperature,2)},separators=(',',':')).encode()
    return {'cipher':cipher_name,'nonce':nonce.hex(),'data':ctr_crypt(c,plain,nonce).hex()}
def receive(p,key):
    c=CIPHERS[p['cipher']](key); n=bytes.fromhex(p['nonce']); return json.loads(ctr_crypt(c,bytes.fromhex(p['data']),n))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--cipher',default='LED-64/64',choices=list(CIPHERS)); ap.add_argument('--transport',default='loopback',choices=['loopback','serial']); ap.add_argument('--port'); ap.add_argument('--baud',type=int,default=115200); ap.add_argument('--count',type=int,default=1); ap.add_argument('--once',action='store_true'); a=ap.parse_args()
    key=bytes.fromhex('00112233445566778899aabbccddeeff')
    if a.transport=='serial':
        import serial
        if not a.port: ap.error('--port is required for serial'); ser=serial.Serial(a.port,a.baud,timeout=2)
    for seq in range(a.count):
        p=packet(a.cipher,seq,23.0+seq*.15,key); line=json.dumps(p)
        if a.transport=='loopback': got=receive(p,key); print('NODE ->',line); print('RECEIVER <-',got,'LED temperature displayed')
        else: ser.write((line+'\n').encode()); reply=json.loads(ser.readline()); print('RECEIVER <-',reply)
        if seq+1<a.count: time.sleep(.25)
if __name__=='__main__': main()
