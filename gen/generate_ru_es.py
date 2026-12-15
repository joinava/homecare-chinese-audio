import json, os, subprocess, requests
from concurrent.futures import ThreadPoolExecutor
KEY=os.environ['ELEVENLABS_API_KEY']
VOICES=json.load(open('voices_ru_es.json'))
OUT='../public/audio'
d=json.load(open('ru_es.json'))
sc=d['coordination']+d['caregiver']
jobs=[]
for s in sc:
  for lang in ('ru','es'):
    os.makedirs(f"{OUT}/{lang}/{s['id']}",exist_ok=True)
    for i,l in enumerate(s['lines']):
      role=l['s']
      if role=='client': role='client_'+s.get('clientGender','f')
      if role=='coordinator': role='agent'
      jobs.append((s,lang,i,VOICES[lang][role]))
def tts(j):
  s,lang,i,v=j
  path=f"{OUT}/{lang}/{s['id']}/{i+1}.mp3"
  if os.path.exists(path): return
  L=s['lines']
  body={'text':L[i][lang],'model_id':'eleven_v4','language_code':lang,'voice_settings':{'stability':0.5,'similarity_boost':0.75,'speed':0.95}}
  if i>0: body['previous_text']=L[i-1][lang]
  if i<len(L)-1: body['next_text']=L[i+1][lang]
  u=f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'
  r=requests.post(u,headers={'xi-api-key':KEY},json=body,timeout=120)
  if r.status_code!=200:
    body.pop('previous_text',None); body.pop('next_text',None)
    r=requests.post(u,headers={'xi-api-key':KEY},json=body,timeout=120)
  r.raise_for_status(); open(path,'wb').write(r.content)
with ThreadPoolExecutor(6) as ex: list(ex.map(tts,jobs))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','0.7','-b:a','128k','/tmp/silence.mp3'],check=True)
for s in sc:
  for lang in ('ru','es'):
    dd=f"{OUT}/{lang}/{s['id']}"; lst=f'{dd}/list.txt'
    with open(lst,'w') as f:
      for i in range(len(s['lines'])):
        f.write(f"file '{os.path.abspath(dd)}/{i+1}.mp3'\n")
        if i<len(s['lines'])-1: f.write("file '/tmp/silence.mp3'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-ac','1','-ar','44100','-b:a','128k',f'{OUT}/{lang}/{s["id"]}.mp3'],check=True)
    os.remove(lst)
print('done',len(jobs))
