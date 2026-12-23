import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';

const labels={sparse:'Лексический',dense:'Семантический',hybrid:'Гибридный'};
const tabs=[['search','Поиск'],['notes','Заметки'],['compare','Сравнение']];

async function api(path, method='GET', body) {
  const response=await fetch(path,{method,headers:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});
  if(!response.ok){let message=`HTTP ${response.status}`;try{const error=await response.json();message=error.detail||error.message||message;}catch{}throw new Error(message);}
  return response.status===204?null:response.json();
}

function Results({result,onOpen}){
  if(!result)return null;
  return <section className="results"><div className="result-heading"><strong>{result.returned_count} результатов</strong><span className="score-type">{result.score_type}</span></div>
    {result.status==='degraded'&&<p role="alert" className="notice">Семантическая модель недоступна. Показаны результаты лексического поиска.</p>}
    {!result.results.length&&<p className="empty">По запросу ничего не найдено.</p>}
    {result.results.map(row=><article key={row.note_id} className="result"><div className="result-top"><span className="rank">{row.rank}</span><button className="link" onClick={()=>onOpen(row.note_id)}>{row.title||row.note_id}</button></div><p>{row.excerpt}</p><div className="result-meta"><span>Источник: {row.note_id}</span><span>{row.score.toFixed(4)}</span></div></article>)}
  </section>;
}

function App(){
  const [view,setView]=useState('search'),[query,setQuery]=useState(''),[strategy,setStrategy]=useState('hybrid'),[k,setK]=useState(5);
  const [result,setResult]=useState(null),[comparison,setComparison]=useState(null),[notes,setNotes]=useState([]),[selected,setSelected]=useState(null);
  const [title,setTitle]=useState(''),[body,setBody]=useState(''),[editing,setEditing]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(''),[health,setHealth]=useState(null);
  useEffect(()=>{let alive=true;api('/health').then(x=>alive&&setHealth(x)).catch(()=>alive&&setHealth({database:'unavailable',embedding_service:'unavailable'}));return()=>{alive=false};},[]);
  async function run(action){setBusy(true);setError('');try{await action();}catch(e){setError(e.message);}finally{setBusy(false);}}
  function navigate(next){setView(next);setError('');if(next==='notes')run(async()=>setNotes(await api('/notes')));}
  function open(id){run(async()=>{const note=await api(`/notes/${encodeURIComponent(id)}`);setSelected(note);setTitle(note.title);setBody(note.body);setEditing(false);setView('detail');});}
  function create(){setSelected(null);setTitle('');setBody('');setEditing(true);setError('');setView('detail');}
  function save(event){event.preventDefault();run(async()=>{const payload={title,body,...(selected?{revision:selected.revision}:{})};const note=await api(selected?`/notes/${encodeURIComponent(selected.note_id)}`:'/notes',selected?'PUT':'POST',payload);setSelected(note);setTitle(note.title);setBody(note.body);setEditing(false);setResult(null);setComparison(null);});}
  function remove(){if(!window.confirm('Удалить заметку?'))return;run(async()=>{await api(`/notes/${encodeURIComponent(selected.note_id)}`,'DELETE');setSelected(null);setView('notes');setNotes(await api('/notes'));setResult(null);setComparison(null);});}
  function submit(event){event.preventDefault();const compare=view==='compare';if(compare)setComparison(null);else setResult(null);run(async()=>{const payload={query,k};if(compare)setComparison(await api('/search/compare','POST',payload));else setResult(await api('/search','POST',{...payload,strategy}));});}
  const searchView=view==='search'||view==='compare';
  return <div className="layout"><aside><div className="brand"><span className="brand-mark">P</span><div>PKB<span className="brand-sub">База знаний</span></div></div><nav>{tabs.map(([id,label])=><button key={id} disabled={busy} className={view===id||id==='notes'&&view==='detail'?'active':''} onClick={()=>navigate(id)}>{label}</button>)}</nav><div className="system"><small>Состояние системы</small><div><i className={health?.database==='ok'?'ok':'off'}/> PostgreSQL</div><div><i className={health?.embedding_service==='ok'?'ok':'off'}/> Модель embeddings</div><span className="system-caption">{health?health.database==='ok'?'Локальное подключение':'Нет подключения':'Проверка…'}</span></div></aside>
    <main><header><div><h1>{view==='search'?'Поиск по заметкам':view==='compare'?'Сравнение стратегий':view==='notes'?'Мои заметки':selected?selected.title:'Новая заметка'}</h1><p>{view==='search'?'Найдите нужную информацию по содержанию заметок.':view==='compare'?'Один запрос, три метода ранжирования.':view==='notes'?'Хранение и редактирование текстовых заметок.':selected?`Источник: ${selected.note_id}`:'Введите название и текст.'}</p></div>{view==='notes'&&<button className="primary" onClick={create} disabled={busy}>+ Новая заметка</button>}</header>
    {error&&<div className="notice" role="alert">Ошибка: {error}</div>}{busy&&<p className="loading" role="status">Выполняется запрос…</p>}
    {searchView&&<><form className="search-card" onSubmit={submit}><label htmlFor="query">Поисковый запрос</label><div className="search-row"><input id="query" value={query} onChange={e=>setQuery(e.target.value)} required maxLength={500} placeholder="Например, как настроить PostgreSQL"/><button className="primary" disabled={busy||!query.trim()}>{view==='compare'?'Сравнить':'Найти'}</button></div><div className="filters">{view==='search'&&<label>Стратегия<select value={strategy} onChange={e=>setStrategy(e.target.value)}>{Object.entries(labels).map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></label>}<label>Количество результатов<select value={k} onChange={e=>setK(Number(e.target.value))}>{[5,10,20,50].map(n=><option key={n}>{n}</option>)}</select></label></div></form>
      {view==='search'&&<Results result={result} onOpen={open}/>}{view==='compare'&&comparison&&<><p className="caption">Оценки сопоставимы только внутри каждой стратегии.</p><div className="comparison">{Object.keys(labels).map(key=><div key={key} className="column"><h2>{labels[key]}</h2><Results result={comparison.strategies[key]} onOpen={open}/></div>)}</div></>}
      {!busy&&!error&&!(view==='search'?result:comparison)&&<div className="empty panel">Введите запрос, чтобы начать поиск.</div>}</>}
    {view==='notes'&&<div className="panel notes">{!notes.length&&!busy&&<p className="empty">Пока нет заметок. Создайте первую.</p>}{notes.map(note=><article key={note.note_id}><button className="link" onClick={()=>open(note.note_id)} disabled={busy}>{note.title}</button><p>{note.body.slice(0,170)}{note.body.length>170?'…':''}</p><small>{note.note_id} · версия {note.revision}</small></article>)}</div>}
    {view==='detail'&&<div className="panel detail"><button className="secondary" disabled={busy} onClick={()=>navigate('notes')}>← Все заметки</button>{editing?<form onSubmit={save}><label htmlFor="note-title">Название</label><input id="note-title" required maxLength={300} value={title} onChange={e=>setTitle(e.target.value)}/><label htmlFor="note-body">Текст</label><textarea id="note-body" required maxLength={50000} rows={12} value={body} onChange={e=>setBody(e.target.value)}/><button className="primary" disabled={busy||!title.trim()||!body.trim()}>Сохранить</button>{selected&&<button type="button" className="secondary" onClick={()=>setEditing(false)}>Отмена</button>}</form>:<><p className="note-body">{selected?.body}</p><div className="actions"><button className="primary" disabled={busy} onClick={()=>setEditing(true)}>Редактировать</button><button className="danger" disabled={busy} onClick={remove}>Удалить</button></div></>}</div>}
    </main></div>;
}

createRoot(document.getElementById('root')).render(<App/>);
