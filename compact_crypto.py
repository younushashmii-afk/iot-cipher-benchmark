"""Small, dependency-free reference ciphers used by the benchmark.

All block ciphers expose encrypt_block(bytes)->bytes. CTR mode is shared.
The code favors auditability over Python speed and mirrors common embedded
implementations (little-endian word packing for SPECK/SIMON).
"""
from typing import Callable

MASK32 = 0xffffffff

def _rol(x, r, n=32):
    m=(1<<n)-1; return ((x<<r)|(x>>(n-r))) & m
def _ror(x, r, n=32):
    m=(1<<n)-1; return ((x>>r)|(x<<(n-r))) & m

class Speck64_128:
    block_size=8; name="SPECK-64/128"
    def __init__(self,key):
        if len(key)!=16: raise ValueError("SPECK-64/128 needs 16-byte key")
        k=list(int.from_bytes(key[i:i+4],'little') for i in range(0,16,4))
        self.rk=[k[0]]
        l=k[1:]
        for i in range(27):
            l.append(((_ror(l[i],8)+self.rk[i]) & MASK32)^i)
            self.rk.append(_rol(self.rk[i],3)^l[i+3])
    def encrypt_block(self,b):
        # The published byte serialization is (y, x), while the round
        # function is defined over (x, y).
        y=int.from_bytes(b[:4],'little'); x=int.from_bytes(b[4:],'little')
        for k in self.rk:
            x=((_ror(x,8)+y) & MASK32)^k; y=_rol(y,3)^x
        return x.to_bytes(4,'little')+y.to_bytes(4,'little')

class Simon64_128:
    block_size=8; name="SIMON-64/128"
    # z3, written least-significant bit first as specified by SIMON.
    _z="11011011101011000110010111100000010010001010011100110100001111"
    def __init__(self,key):
        if len(key)!=16: raise ValueError("SIMON64/128 needs 16-byte key")
        k=[int.from_bytes(key[i:i+4],'little') for i in range(0,16,4)]
        self.rk=k[:]
        for i in range(4,44):
            t=_ror(self.rk[i-1],3)^self.rk[i-3]
            t ^= _ror(t,1)
            self.rk.append((~self.rk[i-4] ^ t ^ int(self._z[(i-4)%62]) ^ 3)&MASK32)
    def encrypt_block(self,b):
        y=int.from_bytes(b[:4],'little'); x=int.from_bytes(b[4:],'little')
        for k in self.rk:
            x,y=(y ^ (_rol(x,1)&_rol(x,8)) ^ _rol(x,2) ^ k)&MASK32,x
        return x.to_bytes(4,'little')+y.to_bytes(4,'little')

class Gift64_128:
    """GIFT-64/128, nibble-oriented reference implementation."""
    block_size=8; name="GIFT-64/128"
    sbox=(1,10,4,12,6,15,3,9,2,13,11,7,5,0,8,14)
    perm=tuple((i%4)*16+i//4 for i in range(64))
    def __init__(self,key):
        if len(key)!=16: raise ValueError("GIFT-64/128 needs 16-byte key")
        self.k=[int.from_bytes(key[i:i+4],'little') for i in range(0,16,4)]
    @staticmethod
    def _sub(x):
        y=0
        for i in range(16): y |= Gift64_128.sbox[(x>>(4*i))&15] << (4*i)
        return y
    @staticmethod
    def _perm(x):
        y=0
        for i,p in enumerate(Gift64_128.perm): y |= ((x>>i)&1)<<p
        return y
    def encrypt_block(self,b):
        x=int.from_bytes(b,'little'); a,bw=x&0xffffffff,x>>32
        k=self.k[:]
        for r in range(28):
            x=self._sub((bw<<32)|a)
            a=x&0xffffffff; bw=x>>32
            x=self._perm((bw<<32)|a); a=x&0xffffffff; bw=x>>32
            a ^= k[0]; bw ^= k[1]
            a ^= (1 << 0) | (1 << 16)
            # rotate the 128-bit key words (GIFT-128 schedule, compact form)
            k=[k[1],k[2],k[3],k[0]]
        return (a|(bw<<32)).to_bytes(8,'little')

class AES128:
    block_size=16; name="AES-128"
    # AES is included as the baseline. PyCryptodome is used when available;
    # this keeps the embedded-focused ciphers dependency-free.
    def __init__(self,key):
        if len(key)!=16: raise ValueError("AES-128 needs 16-byte key")
        try:
            from Crypto.Cipher import AES
            self._cipher=AES.new(key,AES.MODE_ECB)
        except ImportError as e:
            raise RuntimeError("Install pycryptodome for the AES baseline") from e
    def encrypt_block(self,b): return self._cipher.encrypt(b)

class LED:
    block_size=8; name='LED-64/64'; sbox=(0xc,5,6,0xb,9,0,0xa,0xd,3,0xe,0xf,8,4,7,1,2); mc=((4,1,2,2),(8,6,5,6),(0xb,0xe,0xa,9),(2,2,0xf,0xb))
    def __init__(self,key):
        if len(key) not in (8,16): raise ValueError('LED needs an 8- or 16-byte key')
        self.key=key; self.rounds=32 if len(key)==8 else 48; self.name='LED-64/64' if len(key)==8 else 'LED-64/128'
    @staticmethod
    def _mul(a,b):
        z=0
        for _ in range(4):
            if b&1:z^=a
            a=((a<<1)^3) if a&8 else a<<1; b>>=1
        return z&15
    def _add_key(self,s,r):
        start=(r//4*8)%len(self.key); k=(self.key[start:]+self.key)[:8]
        for i,v in enumerate(k): s[i]^=v>>4; s[i+8]^=v&15
    def encrypt_block(self,b):
        s=[x>>4 for x in b]+[x&15 for x in b]
        for r in range(self.rounds):
            if r%4==0:self._add_key(s,r)
            s=[self.sbox[x] for x in s]; s=[s[(i//4)*4+(i-i//4-r%4)%4] for i in range(16)]
            s=[sum(self._mul(self.mc[i][j],s[4*j+c]) for j in range(4))&15 for i in range(4) for c in range(4)]
        self._add_key(s,self.rounds); return bytes((s[i*2]<<4)|s[i*2+1] for i in range(8))

class Present80:
    block_size=8; name='PRESENT-80'; sbox=(0xc,5,6,0xb,9,0,0xa,0xd,3,0xe,0xf,8,4,7,1,2)
    def __init__(self,key):
        if len(key)!=10: raise ValueError('PRESENT-80 needs 10-byte key')
        k=int.from_bytes(key,'big'); self.rk=[]
        for r in range(32):
            self.rk.append((k>>16)&((1<<64)-1)); k=((k<<61)|(k>>19))&((1<<80)-1); k=(self.sbox[k>>76]<<76)|(k&((1<<76)-1)); k^=(r+1)<<15
    def encrypt_block(self,b):
        x=int.from_bytes(b,'big')
        for r in range(31):
            x^=self.rk[r]; x=sum(self.sbox[(x>>(4*i))&15]<<(4*i) for i in range(16)); y=0
            for i in range(64): y|=((x>>i)&1)<<((16*i)%63 if i<63 else 63)
            x=y
        return (x^self.rk[31]).to_bytes(8,'big')

class LED64(LED):
    name='LED-64/64'
    def __init__(self,key): super().__init__(key[:8])
class LED128(LED):
    name='LED-64/128'
    def __init__(self,key): super().__init__(key[:16])

def ctr_crypt(cipher, data, nonce=b'\0'*8, initial_counter=0):
    if len(nonce)!=cipher.block_size//2: raise ValueError("nonce must be half a block")
    out=bytearray(); bs=cipher.block_size
    for off in range(0,len(data),bs):
        ctr=(initial_counter+off//bs).to_bytes(bs//2,'big')
        stream=cipher.encrypt_block(nonce+ctr)
        chunk=data[off:off+bs]
        out.extend(a^b for a,b in zip(chunk,stream))
    return bytes(out)

CIPHERS={c.name:c for c in (LED64,LED128,Present80,AES128)}

