import struct,zlib,subprocess,pathlib
p=pathlib.Path('www');p.mkdir(exist_ok=True)
for s in (192,512):
 def pixel(x,y):
  for r in range(3):
   for c in range(3):
    if s*(.18+c*.22)<=x<s*(.37+c*.22) and s*(.14+r*.25)<=y<s*(.36+r*.25):return bytes.fromhex('39d9a4' if r==1 and c==1 else '285c56')
  return bytes.fromhex('101820')
 def chunk(k,v):return struct.pack('!I',len(v))+k+v+struct.pack('!I',zlib.crc32(k+v)&0xffffffff)
 raw=b''.join(b'\0'+b''.join(pixel(x,y) for x in range(s)) for y in range(s))
 (p/f'icon-{s}.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',s,s,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','testsrc2=size=360x640:rate=24','-t','12','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(p/'demo.mp4')],check=True)
