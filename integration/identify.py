"""DudZ | Bounded file identification only. Never loads weights or runs model code."""
from pathlib import Path
import argparse,struct,zlib

LIMIT = 64 << 20
WIDTH = {0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}

def need(value):
    if not value:
        raise ValueError("Unsupported or incomplete header")

def identify(path):
    path = Path(path)
    size = path.stat().st_size
    with path.open("rb") as f:
        def take(n):
            need(0 <= n <= min(size,LIMIT)-f.tell())
            data = f.read(n)
            need(len(data)==n)
            return data
        def val(fmt):
            return struct.unpack("<"+fmt,take(struct.calcsize("<"+fmt)))[0]
        def skip(n):
            need(0 <= n <= min(size,LIMIT)-f.tell())
            f.seek(n,1)
        if path.suffix.lower()==".dosm":
            h = take(140)
            magic,offset,blocks,files,slots,total,count,bases,_,_,_,_,length = struct.unpack_from("<8s12Q",h)
            need(magic==b"DUDZOS2\n" and length==size and 140<=offset<size)
            need(0<=bases<blocks and files==1 and slots==2 and total>0 and count==(total+65535)//65536)
            need(zlib.crc32(h[:136])==struct.unpack_from("<I",h,136)[0])
            return "Osmium revision 2 candidate"
        need(path.suffix.lower()==".kz" and take(4)==b"GGUF" and val("I")==3)
        tensors,fields = val("Q"),val("Q")
        need(0<tensors<=100000 and fields<=100000)
        align=32
        budget=1000000
        for _ in range(fields):
            n=val("Q")
            need(n<=4096)
            key=take(n)
            kind=val("I")
            if key==b"general.alignment":
                need(kind==4)
                align=val("I")
                need(0<align<=65536 and align & (align-1)==0)
                continue
            count=1
            if kind==9:
                kind,count=val("I"),val("Q")
            if kind==8:
                budget-=count
                need(budget>=0)
                for _ in range(count):
                    skip(val("Q"))
            else:
                need(kind in WIDTH)
                skip(WIDTH[kind]*count)
        for _ in range(tensors):
            skip(val("Q"))
            dims=val("I")
            need(1<=dims<=4)
            skip(8*dims+12)
        skip((-f.tell())%align)
        need(take(8)==b"DUDZKZ22" and val("Q")==tensors)
        end=f.tell()+40*tensors
        ranges=[]
        for _ in range(tensors):
            _,raw,pos,length,_,_=struct.unpack("<4Q2I",take(40))
            need(raw>0 and end<=pos and 0<length<=size-32-pos)
            ranges.append((pos,pos+length))
        ranges.sort()
        need(all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])))
        return "Kestrel KZ22 candidate"

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    try:
        print(identify(p.parse_args().file))
    except (ValueError,OSError) as e:
        raise SystemExit(str(e))
