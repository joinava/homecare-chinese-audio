import { useEffect, useRef, useState } from 'react'
import { Pause, Play, Volume2, HeartPulse } from 'lucide-react'
import scenarios from './data/scenarios.json'

type Lang = 'zh' | 'yue'
type Line = { s: string; en: string; zh: string; yue: string }
type Scenario = { id: string; title: string; clientGender: string; lines: Line[] }

const LANGS: Record<Lang, { label: string; native: string; voice: string }> = {
  zh: { label: 'Mandarin', native: '普通话', voice: 'Simplified Chinese' },
  yue: { label: 'Cantonese', native: '粵語', voice: 'Traditional Chinese (Hong Kong)' },
}

const TITLES: Record<string, Record<Lang, string>> = {
  'morning-checkin': { zh: '早晨问候与健康检查', yue: '早晨問候同健康檢查' },
  medication: { zh: '提醒服药', yue: '提醒食藥' },
  bathing: { zh: '洗澡与个人护理', yue: '沖涼同個人護理' },
  meal: { zh: '准备餐食与饮食要求', yue: '準備膳食同飲食要求' },
  mobility: { zh: '散步与防跌倒', yue: '行路同防跌' },
  unwell: { zh: '长者身体不适', yue: '長者身體唔舒服' },
  'schedule-change': { zh: '与家属沟通更换班次', yue: '同家屬傾更換更期' },
  'end-of-visit': { zh: '结束探访与下次预约', yue: '完結探訪同下次預約' },
}

const SPEAKERS: Record<string, { en: string; zh: string; yue: string; color: string }> = {
  caregiver: { en: 'Caregiver', zh: '护理员', yue: '護理員', color: 'bg-teal-100 text-teal-800' },
  coordinator: { en: 'Agency coordinator', zh: '机构协调员', yue: '公司協調員', color: 'bg-indigo-100 text-indigo-800' },
  client: { en: 'Client', zh: '长者', yue: '長者', color: 'bg-amber-100 text-amber-800' },
  family: { en: 'Family member', zh: '家属', yue: '家屬', color: 'bg-rose-100 text-rose-800' },
}

type Playing = { key: string; line: number | null } | null

function ScenarioCard({
  sc, lang, playing, onPlay,
}: { sc: Scenario; lang: Lang; playing: Playing; onPlay: (key: string, src: string, line: number | null) => void }) {
  const key = `${lang}/${sc.id}`
  const fullActive = playing?.key === key && playing.line === null
  return (
    <article className="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      <header className="flex items-center justify-between gap-4 p-5 border-b border-slate-100">
        <div>
          <h3 className="text-lg font-semibold text-slate-900">{TITLES[sc.id][lang]}</h3>
          <p className="text-sm text-slate-500">{sc.title}</p>
        </div>
        <button
          onClick={() => onPlay(key, `/audio/${lang}/${sc.id}.mp3`, null)}
          className={`flex items-center gap-2 rounded-full px-4 py-2 text-sm font-medium transition ${fullActive ? 'bg-slate-900 text-white' : 'bg-teal-600 text-white hover:bg-teal-700'}`}
        >
          {fullActive ? <Pause size={16} /> : <Play size={16} />}
          {fullActive ? 'Pause' : 'Play conversation'}
        </button>
      </header>
      <ol className="divide-y divide-slate-100">
        {sc.lines.map((l, i) => {
          const active = playing?.key === key && playing.line === i
          const sp = SPEAKERS[l.s]
          return (
            <li key={i} className={`flex gap-3 p-4 transition ${active ? 'bg-teal-50' : ''}`}>
              <button
                aria-label="Play line"
                onClick={() => onPlay(key, `/audio/${lang}/${sc.id}/${i + 1}.mp3`, i)}
                className={`mt-1 h-8 w-8 shrink-0 rounded-full flex items-center justify-center border transition ${active ? 'bg-teal-600 border-teal-600 text-white' : 'border-slate-300 text-slate-500 hover:border-teal-600 hover:text-teal-600'}`}
              >
                {active ? <Pause size={14} /> : <Volume2 size={14} />}
              </button>
              <div className="min-w-0">
                <span className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${sp.color}`}>
                  {sp[lang]} · {sp.en}
                </span>
                <p className="mt-1 text-lg leading-relaxed text-slate-900">{l[lang]}</p>
                <p className="text-sm text-slate-500">{l.en}</p>
              </div>
            </li>
          )
        })}
      </ol>
    </article>
  )
}

export default function App() {
  const [lang, setLang] = useState<Lang>('yue')
  const [playing, setPlaying] = useState<Playing>(null)
  const audio = useRef<HTMLAudioElement | null>(null)

  useEffect(() => {
    audio.current?.pause()
    setPlaying(null)
  }, [lang])

  const onPlay = (key: string, src: string, line: number | null) => {
    if (playing?.key === key && playing.line === line) {
      audio.current?.pause()
      setPlaying(null)
      return
    }
    audio.current?.pause()
    const a = new Audio(src)
    a.onended = () => setPlaying(null)
    a.play()
    audio.current = a
    setPlaying({ key, line })
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-teal-50 to-slate-50">
      <div className="mx-auto max-w-5xl px-4 py-10">
        <header className="text-center">
          <div className="inline-flex items-center gap-2 rounded-full bg-white px-3 py-1 text-sm text-teal-700 shadow-sm">
            <HeartPulse size={16} /> Home care voice library
          </div>
          <h1 className="mt-4 text-4xl font-bold tracking-tight text-slate-900">
            Home Care Conversations in Chinese
          </h1>
          <p className="mt-2 text-xl text-slate-600">居家护理常用对话 · 居家護理常用對話</p>
          <p className="mx-auto mt-4 max-w-2xl text-slate-600">
            Eight everyday home care scenarios voiced in Mandarin and Cantonese with ElevenLabs.
            Play the full conversation or tap any line to hear it on its own.
          </p>
          <div className="mt-6 inline-flex rounded-full bg-white p-1 shadow-sm">
            {(Object.keys(LANGS) as Lang[]).map((l) => (
              <button
                key={l}
                onClick={() => setLang(l)}
                className={`rounded-full px-5 py-2 text-sm font-medium transition ${lang === l ? 'bg-teal-600 text-white' : 'text-slate-600 hover:text-slate-900'}`}
              >
                {LANGS[l].native} · {LANGS[l].label}
              </button>
            ))}
          </div>
          <p className="mt-2 text-xs text-slate-500">Script: {LANGS[lang].voice}</p>
        </header>
        <main className="mt-10 grid gap-6 md:grid-cols-2">
          {(scenarios as Scenario[]).map((sc) => (
            <ScenarioCard key={sc.id} sc={sc} lang={lang} playing={playing} onPlay={onPlay} />
          ))}
        </main>
        <footer className="mt-12 text-center text-xs text-slate-400">
          Audio generated with the ElevenLabs eleven_v4 model. Names and situations are fictional.
        </footer>
      </div>
    </div>
  )
}
