"""check_voice.py: does a new take still sound like Nigel? Run before animating (PRODUCE.md §3 step 2).
  pip install --break-system-packages librosa praat-parselmouth
  python3 engine/check_voice.py episodes/ep070_* episodes/ep071_* ... episodes/epNNN_new   (8+ good takes + the new one)
Every take opens with the same words, so openerDist (how far a take's "Hello? Is anyone out there?" is from the
others') exposes an accent change; words/s exposes an odd delivery. Added 2026-12-24: the first D76 take had the wrong
accent. It scored 62.0 and 2.32 words/s against 48-58 and 2.36-2.73 for D69-75 and D77-78; the re-record scored 53.8
and 2.54. A take outside the others' range is a warning, not proof; the final judge is the owner's ear.
Needs each folder's voice_raw.mp3 and words_raw.json."""
import sys,json,glob,re,numpy as np,librosa,parselmouth
from concurrent.futures import ProcessPoolExecutor
def load(d):
    p=glob.glob(d+'/voice_raw.mp3'); w=json.load(open(d+'/words_raw.json'))['words']
    y,sr=librosa.load(p[0],sr=16000,mono=True)
    end=next(x['end'] for x in w if x['text'].lower().startswith('there'))
    n=re.search(r'ep0*(\d+)',d).group(1)
    op=y[:int((end+.15)*sr)]; op,_=librosa.effects.trim(op,top_db=35)
    # squeeze silences out of the opener so pauses don't count
    iv=librosa.effects.split(op,top_db=35); op=np.concatenate([op[a:b] for a,b in iv])
    m=librosa.feature.mfcc(y=op,sr=sr,n_mfcc=20,hop_length=160)[1:14]
    s=parselmouth.Sound(y,sr); f0=s.to_pitch(0.01,60,300); f=f0.selected_array['frequency']; t=f0.xs()
    fm=s.to_formant_burg(0.01,5,5000); v=f>0
    F=[np.nanmedian([fm.get_value_at_time(k,x) for x in t[v][::4]]) for k in(1,2,3)]
    iv=librosa.effects.split(y,top_db=35); talk=sum(b-a for a,b in iv)/sr
    full=librosa.feature.mfcc(y=np.concatenate([y[a:b] for a,b in iv]),sr=sr,n_mfcc=20)[1:]
    return n,m,np.median(f[v]),np.std(12*np.log2(f[v]/np.median(f[v]))),F,len(w)/talk,full.mean(1),full.std(1)
def main(ds):
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(load,ds))
    k=len(R);D=np.zeros((k,k));G=np.zeros((k,k)); sd=np.mean([r[7] for r in R],0)
    for i in range(k):
        for j in range(k):
            if i<j:
                a,b=R[i][1],R[j][1]; a=(a-a.mean(1,keepdims=1)); b=(b-b.mean(1,keepdims=1))
                c,wp=librosa.sequence.dtw(a,b); D[i,j]=D[j,i]=c[-1,-1]/len(wp)
                G[i,j]=G[j,i]=np.linalg.norm((R[i][6]-R[j][6])/sd)
    print('take  openerDist  timbreDist  F0  F0sd(st)  F1 F2 F3  words/s')
    for i,r in enumerate(R):
        o=[j for j in range(k) if j!=i]
        print(f"{r[0]:>5} {np.median(D[i,o]):9.1f} {np.median(G[i,o]):10.2f} {r[2]:7.1f} {r[3]:6.2f}  {r[4][0]:.0f} {r[4][1]:.0f} {r[4][2]:.0f}  {r[5]:.2f}")
if __name__=='__main__': main(sys.argv[1:])
