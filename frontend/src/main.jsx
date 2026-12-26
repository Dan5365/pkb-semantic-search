import React, {useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import '@fontsource/forum';
import '@fontsource-variable/commissioner';
import './style.css';
import {api, notePath} from './api.js';
import {createSky} from './sky.js';
import {ownTitle, plural, seedQuery, shortText} from './text.js';
import {colors, Constellation, Marked, NoteForm, NoteList, NoteView, Panel, strategies} from './Panel.jsx';

const LIMITS = [7, 10, 20];
const THREE = ['sparse', 'hybrid', 'dense'];
const EMPTY_MAP = {stars: [], constellations: []};

function readRecent() {
  try { const list = JSON.parse(localStorage.getItem('pkb-recent')); return Array.isArray(list) ? list.filter(q => typeof q === 'string') : []; } catch { return []; }
}

function systemText(health) {
  if (!health) return 'Проверка подключения…';
  if (health.database !== 'ok') return 'База недоступна';
  return health.embedding_service === 'ok' ? 'База и модель работают' : 'База работает, модель недоступна';
}

function useNarrow() {
  const [query] = useState(() => window.matchMedia('(max-width: 760px)')), [narrow, setNarrow] = useState(query.matches);
  useEffect(() => { const update = () => setNarrow(query.matches); query.addEventListener('change', update); return () => query.removeEventListener('change', update); }, [query]);
  return narrow;
}

function App() {
  const [input, setInput] = useState(''), [mode, setMode] = useState('hybrid'), [limit, setLimit] = useState(LIMITS[0]);
  const [found, setFound] = useState(null), [recent, setRecent] = useState(readRecent);
  const [notes, setNotes] = useState([]), [map, setMap] = useState(EMPTY_MAP), [panel, setPanel] = useState(null), [health, setHealth] = useState(null);
  const [searching, setSearching] = useState(false), [busy, setBusy] = useState(false), [error, setError] = useState(''), [panelError, setPanelError] = useState('');
  const [names, setNames] = useState([]), [hover, setHover] = useState(''), [mapped, setMapped] = useState(false);
  const canvas = useRef(null), backdrop = useRef(null), dock = useRef(null), strip = useRef(null), sky = useRef(null), handlers = useRef({});
  const request = useRef(0), dirty = useRef(false), narrow = useNarrow();

  // Без модели сервер отдаёт лексическую выдачу под всеми именами, сравнивать нечего
  const view = found?.degraded ? 'sparse' : mode, shown = useMemo(() => !found ? [] : view === 'all' ? THREE : [view], [found, view]);
  const byId = useMemo(() => new Map(notes.map(n => [n.note_id, n])), [notes]);
  const groupOf = useMemo(() => new Map(map.stars.map(s => [s.note_id, s.constellation])), [map]);
  const groupName = id => map.constellations.find(c => c.id === id)?.name || '';
  const openId = panel?.kind === 'note' ? panel.note.note_id : '', group = panel?.kind === 'group' ? panel.id : null;

  const load = useCallback(async () => {
    // Первая раскладка звёзд занимает несколько секунд, список заметок её не ждёт
    const stars = api('/map').then(setMap).finally(() => setMapped(true));
    await Promise.all([api('/notes').then(setNotes), stars]);
  }, []);
  useEffect(() => {
    api('/health').then(setHealth).catch(() => setHealth({database: 'unavailable'}));
    load().catch(e => setError(e.message));
  }, [load]);

  useEffect(() => {
    sky.current = createSky({
      canvas: canvas.current, backdrop: backdrop.current,
      onPick: id => id ? handlers.current.open(id) : handlers.current.close(),
      onGroup: id => handlers.current.showPanel({kind: 'group', id}), onHover: setHover,
    });
    return () => sky.current.destroy();
  }, []);
  useEffect(() => {
    const stars = map.stars.filter(s => byId.has(s.note_id)).map(s => { const n = byId.get(s.note_id); return {id: s.note_id, p: s.position, group: s.constellation, label: ownTitle(n) || n.body}; });
    sky.current.setStars(stars, Object.fromEntries(map.constellations.map(c => [c.id, c.name])));
  }, [map, byId]);
  useEffect(() => {
    sky.current.setViews(shown.map(key => ({key, color: colors[key], hits: found.result[key].map(r => ({id: r.note_id, rank: r.rank}))})));
  }, [found, shown]);
  // Куда смотрит камера: на открытую заметку, созвездие, найденное или всё небо
  useEffect(() => {
    const s = sky.current; s.setOpen(openId); s.setGroup(group);
    if (openId) s.fly(openId);
    else if (group !== null) s.fit(map.stars.filter(x => x.constellation === group).map(x => x.note_id));
    else if (found) s.fit(shown.flatMap(key => found.result[key].map(r => r.note_id)));
    else s.home();
  }, [openId, group, found, shown, map, narrow]);

  // Небо занимает место, свободное от списка, карточки и строки запроса
  useLayoutEffect(() => {
    const place = () => {
      const below = dock.current.offsetHeight, one = found && view !== 'all';
      document.body.style.setProperty('--dock', `${below}px`);
      sky.current?.setArea({narrow, left: !narrow && one ? 340 : 0, right: panel && !narrow ? 428 : 0, top: narrow ? 80 : view === 'all' && found ? 165 : 50, ground: narrow && panel ? window.innerHeight * .64 + 8 : below + (narrow && strip.current ? strip.current.offsetHeight + 40 : 44)});
      setNames(found && view === 'all' && sky.current ? THREE.map((key, i) => { const b = sky.current.viewBox(i, 3); return {key, left: narrow ? 16 : b.x + b.w / 2, top: narrow ? b.y + 6 : 104}; }) : []);
    };
    // Небо создаётся в эффекте после первой разметки, поэтому первый замер идёт следующим кадром
    const first = requestAnimationFrame(place), watcher = new ResizeObserver(place);
    watcher.observe(dock.current); watcher.observe(document.body);
    return () => { cancelAnimationFrame(first); watcher.disconnect(); };
  }, [found, view, panel !== null, narrow]);

  // seed — заметка, от которой идёт поиск: сама она в выдаче не нужна
  async function search(query, seed, k = limit) {
    const mine = ++request.current;
    setSearching(true); setError('');
    try {
      const data = await api('/search/compare', 'POST', {query, k: seed ? k + 1 : k});
      if (mine !== request.current) return;
      const degraded = Object.values(data.strategies).some(s => s.status === 'degraded'), result = {};
      for (const key of Object.keys(strategies)) {
        const rows = degraded && key !== 'sparse' ? [] : data.strategies[key].results;
        result[key] = rows.filter(r => r.note_id !== seed).slice(0, k).map((r, i) => ({...r, rank: i + 1}));
      }
      setFound({result, degraded, limit: k, query, seed}); setInput(query);
    } catch (e) {
      if (mine === request.current) setError(e.message);
    } finally {
      if (mine === request.current) setSearching(false);
    }
  }
  function ask(query) {
    if (!close()) return;
    const next = [query, ...recent.filter(q => q !== query)].slice(0, 6);
    setRecent(next);
    try { localStorage.setItem('pkb-recent', JSON.stringify(next)); } catch { /* без истории можно работать */ }
    search(query);
  }
  function reset() {
    if (!close()) return;
    request.current++; setSearching(false); setFound(null); setInput(''); setMode('hybrid'); setError('');
  }

  function showPanel(next) {
    if (dirty.current && !window.confirm('Закрыть без сохранения?')) return false;
    dirty.current = false; setPanelError(''); setHover(''); setPanel(next);
    return true;
  }
  const close = () => showPanel(null);
  async function open(id) {
    setError('');
    try { const note = await api(notePath(id)); showPanel({kind: 'note', note}); } catch (e) { setError(e.message); }
  }
  async function run(action) {
    setBusy(true); setPanelError('');
    try { await action(); } catch (e) { setPanelError(e.message); } finally { setBusy(false); }
  }
  const save = values => run(async () => {
    const old = panel.note;
    const note = await api(old ? notePath(old.note_id) : '/notes', old ? 'PUT' : 'POST', old ? {...values, revision: old.revision} : values);
    dirty.current = false;
    await load().catch(e => setError(e.message));
    showPanel({kind: 'note', note});
    if (found) await search(found.query, found.seed, found.limit);
  });
  const remove = () => run(async () => {
    const id = panel.note.note_id;
    await api(notePath(id), 'DELETE');
    showPanel(null);
    await load().catch(e => setError(e.message));
    if (found?.seed === id) reset(); else if (found) await search(found.query, found.seed, found.limit);
  });
  handlers.current = {open, close, showPanel};

  useEffect(() => {
    const key = e => { if (e.key !== 'Escape') return; if (panel) close(); else if (found) reset(); };
    document.addEventListener('keydown', key);
    return () => document.removeEventListener('keydown', key);
  });

  const point = id => { setHover(id); sky.current.setHover(id); };
  const rowProps = {onOpen: open, onHover: point};
  const near = useMemo(() => (map.stars.find(s => s.note_id === openId)?.similar ?? []).map(id => byId.get(id)).filter(Boolean), [map, openId, byId]);
  const both = found ? found.result.sparse.filter(r => found.result.dense.some(d => d.note_id === r.note_id)).length : 0;
  const caption = !panel ? '' : panel.kind === 'note' ? `${groupName(groupOf.get(openId)) ? `Созвездие «${groupName(groupOf.get(openId))}», ` : ''}${openId.slice(0, 8)}, версия ${panel.note.revision}`
    : panel.kind === 'edit' ? (panel.note ? `Правка ${panel.note.note_id.slice(0, 8)}` : 'Новая заметка') : panel.kind === 'group' ? 'Созвездие' : plural(notes.length, 'заметка', 'заметки', 'заметок');

  return <div className={panel ? 'with-panel' : ''}>
    <canvas ref={backdrop} aria-hidden="true"/>
    <canvas ref={canvas} className="stars" role="img" aria-label="Карта заметок в виде звёздного неба. Те же заметки доступны списком через кнопку «Все заметки»."/>
    <div className="title"><h1>Небо заметок</h1><p>{found ? (view === 'all' ? '' : 'Свет ведёт к тому, что нашлось. Чем ярче луч, тем выше место.') : `${plural(notes.length, 'заметка', 'заметки', 'заметок')}. Звёзды разложены по смыслу, но приблизительно. Небо можно крутить и приближать.`}</p></div>
    <div className="tools"><button onClick={() => showPanel({kind: 'list'})}>Все заметки</button><button onClick={() => showPanel({kind: 'edit'})}>Новая заметка</button></div>
    {error && <p className="notice" role="alert">{error}</p>}
    {found?.degraded && <p className="notice" role="alert">Модель недоступна, поэтому показан только поиск по словам.</p>}

    {found && view !== 'all' && <ol className="hits" ref={strip} aria-label="Найденные заметки">
      {found.result[view].map(r => <li key={r.note_id}><button className={r.note_id === (hover || openId) ? 'on' : ''} style={{'--c': colors[view]}} onClick={() => open(r.note_id)} onMouseEnter={() => point(r.note_id)} onMouseLeave={() => point('')}>
        <b>{r.rank}</b><span><Marked text={shortText(byId.get(r.note_id) || {title: r.title, body: r.excerpt})} query={found.query}/></span>
      </button></li>)}
      {!found.result[view].length && <li><p>{view === 'sparse' ? 'Таких слов в заметках нет.' : 'Ничего не нашлось.'}</p></li>}
    </ol>}
    {names.map(({key, left, top}) => <div key={key} className="sky-name" style={{'--c': colors[key], left, top}}>{strategies[key]}<small>{key === 'hybrid' ? `слова и смысл сошлись на ${both} из ${found?.limit}` : `найдено ${found?.result[key].length}`}</small></div>)}

    <div className="dock" ref={dock}>
      {found ? <div className="modes" role="group" aria-label="Стратегия">
        {Object.entries({...strategies, all: 'Три неба'}).map(([key, name]) => <button key={key} aria-pressed={view === key} disabled={found.degraded && key !== 'sparse'} onClick={() => { if (close()) setMode(key); }}>{colors[key] && <i style={{'--c': colors[key]}}/>}{name}</button>)}
        <select aria-label="Количество результатов" value={limit} disabled={searching} onChange={e => { const k = Number(e.target.value); setLimit(k); search(found.query, found.seed, k); }}>{LIMITS.map(n => <option key={n} value={n}>первые {n}</option>)}</select>
      </div> : <div className="tries" aria-label="Недавние запросы">{recent.map(q => <button key={q} onClick={() => ask(q)}>{q}</button>)}</div>}
      <form className="ask" role="search" onSubmit={e => { e.preventDefault(); if (input.trim()) ask(input.trim()); }}>
        <input id="query" aria-label="Поисковый запрос" maxLength={500} autoComplete="off" placeholder="О чём вспомнить?" value={input} onChange={e => setInput(e.target.value)}/>
        {found && <button type="button" onClick={reset}>Сбросить</button>}
        <button className="solid" disabled={searching || !input.trim()}>Найти</button>
      </form>
      <p className="status" role="status">{searching ? 'Ищу…' : mapped ? systemText(health) : 'Раскладываю звёзды…'}</p>
    </div>

    {panel && <Panel key={`${panel.kind}${openId}${group ?? ''}`} label={{note: 'Заметка', edit: 'Правка', list: 'Все заметки', group: 'Созвездие'}[panel.kind]} caption={caption} onClose={close}>
      {panelError && <p className="error" role="alert">{panelError}</p>}
      {panel.kind === 'note' && <NoteView note={panel.note} found={found} near={near} busy={busy} {...rowProps} onEdit={() => showPanel({kind: 'edit', note: panel.note})} onDelete={remove} onSeed={() => { const {note} = panel; close(); search(seedQuery(note.body), note.note_id); }}/>}
      {panel.kind === 'edit' && <NoteForm note={panel.note} busy={busy} onSave={save} onDirty={value => { dirty.current = value; }}/>}
      {panel.kind === 'list' && <NoteList notes={notes} {...rowProps}/>}
      {panel.kind === 'group' && <Constellation name={groupName(panel.id)} notes={notes.filter(n => groupOf.get(n.note_id) === panel.id)} {...rowProps}/>}
    </Panel>}
  </div>;
}

createRoot(document.getElementById('root')).render(<App/>);
