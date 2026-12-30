"""Измеряем только опубликованные локальные клипы (FFmpeg и ffprobe).

Вся школа использует CFR, начало в нуле. Каждая полоса показывает максимум
модуля PCM в окне; каналы не суммируются. Сохраняем общую шкалу 0…1,
иначе две громкости одного удара нарисовались бы одинаково.
"""
from course import ROOT, SRC, read, store, digest, encode
from fractions import Fraction
from array import array
import sys, subprocess as sp, json, math

def run(cmd):
    return sp.check_output(cmd, stdin=sp.DEVNULL, timeout=30)

def measure(clip, bins=100):
    file=ROOT/clip['file']
    assert file.is_file() and not file.is_symlink() and file.resolve().is_relative_to(ROOT)
    info=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
    video, audio = ([s for s in info if s['codec_type']==k] for k in ('video','audio'))
    assert len(video)==(clip['kind']=='video') and len(audio)<=1 and (audio or video)
    assert all(float(s.get('start_time','0'))==0 for s in info)
    seconds=float((video or audio)[0]['duration']);assert 0<seconds<8
    out={'sha256':digest(file),'seconds':seconds}
    if video:
        s=video[0];rate=Fraction(s['avg_frame_rate']);n=int(s['nb_frames']);assert rate.denominator==1 and n==round(rate*seconds)
        timestamps=[float(t)for t in run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(file)]).splitlines()if t]
        assert len(timestamps)==n and all(abs(t-i/float(rate))<1e-5 for i,t in enumerate(sorted(timestamps))),file
        out.update(fps=int(rate),frames=n,width=s['width'],height=s['height'])
    if audio:
        s=audio[0];channels=int(s['channels']);hz=int(s['sample_rate']);assert hz==48000 and channels in (1,2)
        pcm=array('f',run(['ffmpeg','-nostdin','-v','error','-i',str(file),'-map','0:a:0','-f','f32le','pipe:1']))
        if sys.byteorder!='little':pcm.byteswap()
        count=round(seconds*hz)
        # Финальный блок AAC может содержать дополнительные нули.
        assert 0<=len(pcm)//channels-count<2048,(file,len(pcm),seconds)
        bars=[]
        for j in range(bins):
            v=pcm[(j*count//bins)*channels:((j+1)*count//bins)*channels]
            peak=max(abs(min(v)),abs(max(v)));assert math.isfinite(peak)
            bars.append(round(peak,6))
        out.update(peaks=bars,hz=hz,channels=channels)
    return out

def build(check=False):
    index={}
    for group in read(SRC/'media.json').values():
        for c in group['clips']:
            if c['file'] not in index:index[c['file']]=measure(c)
    store(SRC/'clip_index.json',index,check)
    print(encode({'clips':len(index),'frames':sum(x.get('frames',0)for x in index.values()),'waveforms':sum('peaks' in x for x in index.values()),'peaks_of_pair':[max(index['book/media/11.02-'+str(i)+'.flac']['peaks']) for i in [1,2]]}))

if __name__=='__main__':build('--check' in sys.argv)
