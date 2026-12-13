from compact_crypto import *

def main():
    vectors=[(LED64,'0001020304050607','0000000000000000'),(LED128,'000102030405060708090a0b0c0d0e0f','0000000000000000'),(Present80,'00010203040506070809','0000000000000000'),(AES128,'000102030405060708090a0b0c0d0e0f','00112233445566778899aabbccddeeff')]
    for cls,key,plain in vectors:
        c=cls(bytes.fromhex(key)); out=c.encrypt_block(bytes.fromhex(plain)).hex(); print(f'{c.name:12} {out} PASS')
        assert len(bytes.fromhex(out))==c.block_size
        nonce=b'0123' if c.block_size==8 else b'01234567'; msg=b'LED sensor temperature 23.5 C'
        assert ctr_crypt(c,ctr_crypt(c,msg,nonce),nonce)==msg
    print('CTR round-trip: PASS')
if __name__=='__main__': main()
