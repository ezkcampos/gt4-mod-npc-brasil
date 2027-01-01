"""Le as texturas de um KN5 (PNG ou DDS) como imagens RGBA."""
import struct,io
from PIL import Image
import texture2ddecoder as t2
def dec(b):
    if b[:4]!=b'DDS ': return Image.open(io.BytesIO(b)).convert('RGBA')
    h,w=struct.unpack_from('<II',b,12); fcc=b[84:88]; off=128
    if fcc==b'DX10':
        f=struct.unpack_from('<I',b,128)[0]; off=148
        fn={98:t2.decode_bc7,99:t2.decode_bc7,71:t2.decode_bc1,77:t2.decode_bc3,83:t2.decode_bc5}[f]
    else:
        fn={b'DXT1':t2.decode_bc1,b'DXT5':t2.decode_bc3,b'ATI2':t2.decode_bc5,b'BC5U':t2.decode_bc5}[fcc]
    return Image.frombytes('RGBA',(w,h),fn(b[off:],w,h),'raw','BGRA')
