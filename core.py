"""Pure, offline audit logic. No external service calls."""
from datetime import datetime, timezone
import math,statistics

def integer(v, low=0, high=10**12):
    if type(v) is not int or not low<=v<=high: raise ValueError("invalid integer")
    return v

def number(v, low, high):
    if type(v) not in (int,float) or not low<=v<=high or not math.isfinite(v): raise ValueError("invalid number")
    return v

def sequence(v, limit=10000):
    if not isinstance(v,list) or len(v)>limit: raise ValueError("invalid list")
    return v

def label(v):
    if not isinstance(v,str) or not v.strip() or len(v)>256: raise ValueError("invalid identifier")
    return v

def digest(v):
    if not isinstance(v,str) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v): raise ValueError("invalid SHA256")
    return v

def instant(v):
    if not isinstance(v,str): raise ValueError("invalid timestamp")
    t=datetime.fromisoformat(v.replace("Z","+00:00"))
    if t.tzinfo is None: raise ValueError("timezone required")
    return t.astimezone(timezone.utc)


def frame_rows(rows, size=None, limit=1800):
    rows=sequence(rows,limit)
    if not rows: raise ValueError("empty frames")
    if not isinstance(rows[0],list): raise ValueError("invalid frame")
    n=len(rows[0]) if size is None else size
    if not 1<=n<=65536: raise ValueError("invalid frame size")
    if n*len(rows)>2000000: raise ValueError("too many pixels")
    for f in rows:
        if not isinstance(f,list) or len(f)!=n or any(type(x) is not int or not 0<=x<=255 for x in f):
            raise ValueError("invalid pixels")
    return rows

def pcm(s):
    if not isinstance(s,list) or not 1<=len(s)<=1440000 or any(type(x) is not int or not -32768<=x<=32767 for x in s):
        raise ValueError("invalid PCM")
    return s
def audit(d):
    rate=integer(d["sample_rate"],1000,48000)
    s=pcm(d["samples"]); size=max(1,rate*integer(d.get("window_ms",20),10,200)//1000)
    quiet=number(d.get("quiet_dbfs",-45),-100,0)
    longest=run=0; levels=[]
    for i in range(0,len(s),size):
        chunk=s[i:i+size]; rms=math.sqrt(statistics.fmean(x*x for x in chunk))
        db=20*math.log10(max(1,rms)/32768)
        if db<quiet: run+=len(chunk); longest=max(longest,run)
        else: run=0; levels.append(db)
    clipping=sum(abs(x)>=32760 for x in s)/len(s)
    pause=longest*1000/rate
    active_span=max(levels)-min(levels) if levels else None
    return {"needs_review":pause>=integer(d.get("long_pause_ms",500),100,10000) or clipping>0.001 or not levels,
            "longest_quiet_ms":pause,"clipped_fraction":clipping,"active_level_span_db":active_span}

from media_io import decode_frames,decode_audio,probe,ffjson,local_file

def from_media(path,reference=None):
    return {"sample_rate":8000,"samples":decode_audio(path),"window_ms":20,"quiet_dbfs":-45,"long_pause_ms":500}
