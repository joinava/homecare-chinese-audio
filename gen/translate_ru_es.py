import json,os,requests,concurrent.futures as cf
K=os.environ['OPENAI_API_KEY']
cc=json.load(open('coordination.json')); cg=json.load(open('scenarios.out.json'))
SYS="""You localize short home-care phone dialogues for a demo site of Zingage, an AI care-coordination company. Agency: "ATD Home Health" in New York City.
Input: a scenario JSON with English lines (speaker key "s", text "en"). Output JSON {"title_<L>_en": ..., "desc_<L>_en": ..., "lines":[{"s":..., "<L>":..., "<L>_en":...}]} for target language L.
Rules:
- Write natural, spoken, polite phone language a native speaker in New York would use. Not literal translation. Keep each line about the same length and meaning; keep every fact (times, dates, steps, numbers).
- Localize ALL person names and neighborhoods to fit the language community. Russian: caregivers like Svetlana, Galina, Olga, Tatyana; clients like Mrs. Petrova, Mr. Kogan; neighborhoods Brighton Beach, Sheepshead Bay, Bensonhurst (Brooklyn). Spanish: caregivers like María, Rosa, Carmen, Lucía; clients like Mrs. Rodríguez, Mr. Peña; neighborhoods Washington Heights, the Bronx, Corona (Queens). Keep the agency name "ATD Home Health".
- The AI coordinator is named "Anya" in Russian (координатор Аня) and "Ana" in Spanish (coordinadora Ana). English renders "Coordinator Anya"/"Coordinator Ana".
- "<L>_en" is a faithful English translation of your localized line (with the localized names). Also give localized English title/desc only if names appear; otherwise copy them.
- Use EVV / clock-in terms naturally (Russian: "отметиться по телефону", "отметка прихода/ухода"; Spanish: "marcar la entrada/salida").
- No em dashes. Return only JSON."""
def run(args):
  sc,L=args
  body={"model":"gpt-4.1","temperature":0.3,"response_format":{"type":"json_object"},"messages":[{"role":"system","content":SYS.replace('<L>',L)},{"role":"user","content":f"Target language: {L}\n"+json.dumps({"title":sc['title'],"desc":sc.get('desc',''),"lines":[{"s":l['s'],"en":l['en']} for l in sc['lines']]},ensure_ascii=False)}]}
  r=requests.post('https://api.openai.com/v1/chat/completions',headers={'Authorization':'Bearer '+K},json=body,timeout=180); r.raise_for_status()
  return sc['id'],L,json.loads(r.json()['choices'][0]['message']['content'])
jobs=[(s,L) for s in cc+cg for L in ('ru','es')]
res={}
with cf.ThreadPoolExecutor(8) as ex:
  for sid,L,o in ex.map(run,jobs): res[(sid,L)]=o
def build(src):
  out=[]
  for s in src:
    n={'id':s['id'],'title':s['title'],'desc':s.get('desc',''),'clientGender':s.get('clientGender','f'),'lines':[]}
    ru,es=res[(s['id'],'ru')],res[(s['id'],'es')]
    assert len(ru['lines'])==len(es['lines'])==len(s['lines']),s['id']
    for i,l in enumerate(s['lines']):
      n['lines'].append({'s':l['s'],'ru':ru['lines'][i]['ru'],'ru_en':ru['lines'][i]['ru_en'],'es':es['lines'][i]['es'],'es_en':es['lines'][i]['es_en']})
    out.append(n)
  return out
json.dump({'coordination':build(cc),'caregiver':build(cg)},open('ru_es.json','w'),ensure_ascii=False,indent=1)
print('ok')
