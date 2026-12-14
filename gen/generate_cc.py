import json, os, subprocess, requests
from concurrent.futures import ThreadPoolExecutor
KEY=os.environ['ELEVENLABS_API_KEY']
FEMALE_CLIENT=set()
VOICES={
 'zh':{'agent':'bhJUNIXWQQ94l8eI2VUf','caregiver':'PSvrh6w41Qm19oaaHLca','supervisor':'MI36FIkp9wRP7cpWKPTl','coordinator':'bhJUNIXWQQ94l8eI2VUf','client_m':'MI36FIkp9wRP7cpWKPTl','client_f':'0H4ruoQ81Ei2FCwjW5j1','family':'PSvrh6w41Qm19oaaHLca'},
 'yue':{'agent':'QGkOoAj7YgIlClms2TQU','caregiver':'7qtJVw7zgHfL86X7sndX','supervisor':'Ys8vLfYx46rM7GaqQVf5','coordinator':'QGkOoAj7YgIlClms2TQU','client_m':'Ys8vLfYx46rM7GaqQVf5','client_f':'7qtJVw7zgHfL86X7sndX','family':'7qtJVw7zgHfL86X7sndX'},
}
OUT='../public/audio'
sc=json.load(open('coordination.json'))
for s in sc:
  if s['id']=='schedule-change':
    for l in s['lines']:
      if l['s']=='caregiver': l['s']='coordinator'
  s['clientGender']='f' if s['id'] in FEMALE_CLIENT else 'm'
jobs=[]
for s in sc:
  for lang in ('zh','yue'):
    os.makedirs(f"{OUT}/{lang}/{s['id']}",exist_ok=True)
    for i,l in enumerate(s['lines']):
      role=l['s']
      if role=='client': role='client_'+s['clientGender']
      jobs.append((s,lang,i,VOICES[lang][role]))
def tts(j):
  s,lang,i,v=j
  path=f"{OUT}/{lang}/{s['id']}/{i+1}.mp3"
  if os.path.exists(path): return
  lines=s['lines']
  body={'text':lines[i][lang],'model_id':'eleven_v4','language_code':lang,
        'voice_settings':{'stability':0.5,'similarity_boost':0.75,'speed':0.95}}
  if i>0: body['previous_text']=lines[i-1][lang]
  if i<len(lines)-1: body['next_text']=lines[i+1][lang]
  r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128',headers={'xi-api-key':KEY},json=body,timeout=120)
  if r.status_code!=200:
    body.pop('previous_text',None); body.pop('next_text',None)
    r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128',headers={'xi-api-key':KEY},json=body,timeout=120)
  r.raise_for_status(); open(path,'wb').write(r.content)
with ThreadPoolExecutor(6) as ex: list(ex.map(tts,jobs))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','0.7','-b:a','128k','silence.mp3'],check=True)
for s in sc:
  for lang in ('zh','yue'):
    d=f"{OUT}/{lang}/{s['id']}"
    lst=f'{d}/list.txt'
    with open(lst,'w') as f:
      for i in range(len(s['lines'])):
        f.write(f"file '{os.path.abspath(d)}/{i+1}.mp3'\n")
        if i<len(s['lines'])-1: f.write(f"file '{os.path.abspath('silence.mp3')}'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-ac','1','-ar','44100','-b:a','128k',f'{OUT}/{lang}/{s["id"]}.mp3'],check=True)
    os.remove(lst)
json.dump(sc,open('coordination.out.json','w'),ensure_ascii=False,indent=1)
print('done',len(jobs))
