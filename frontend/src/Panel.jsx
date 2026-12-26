import React, {useEffect, useRef, useState} from 'react';
import {highlight, ownTitle, plural, shortText} from './text.js';

export const strategies = {hybrid: 'Гибрид', sparse: 'По словам', dense: 'По смыслу'};
export const colors = {hybrid: '#ff9fae', sparse: '#ffc861', dense: '#8ccbff'};

export function Marked({text, query}) {
  return highlight(text, query).map(({part, hit}, i) => hit ? <mark key={i}>{part}</mark> : part);
}

// Строки связаны со звёздами: наведение на строку подсвечивает звезду
export function NoteRows({notes, onOpen, onHover}) {
  return <ul className="rows">{notes.map(n => <li key={n.note_id}>
    <button onClick={() => onOpen(n.note_id)} onMouseEnter={() => onHover(n.note_id)} onMouseLeave={() => onHover('')}><span>{shortText(n)}</span></button>
  </li>)}</ul>;
}

export function Panel({label, caption, onClose, children}) {
  const ref = useRef(null);
  useEffect(() => { ref.current.scrollTop = 0; if (!ref.current.contains(document.activeElement)) ref.current.focus({preventScroll: true}); }, []);
  return <aside ref={ref} className="panel" aria-label={label} tabIndex={-1}>
    <div className="panel-top"><span>{caption}</span><button onClick={onClose}>Закрыть</button></div>{children}
  </aside>;
}

export function NoteView({note, found, near, busy, onSeed, onEdit, onDelete, onOpen, onHover}) {
  const [sure, setSure] = useState(false);
  return <>
    {ownTitle(note) && <h2>{note.title}</h2>}
    <p className="note-text"><Marked text={note.body} query={found?.query ?? ''}/></p>
    {found && <dl className="places">{Object.entries(strategies).map(([key, name]) => {
      const row = found.result[key].find(r => r.note_id === note.note_id);
      return <div key={key} style={{'--c': colors[key]}}><dt>{name}</dt><dd>{row ? row.rank : '–'}<small>{row ? `оценка ${row.score.toFixed(4)}` : `ниже первых ${found.limit}`}</small></dd></div>;
    })}</dl>}
    <div className="actions">
      <button className="solid" disabled={busy} onClick={onSeed}>Найти похожие</button>
      <button className="quiet" disabled={busy} onClick={onEdit}>Изменить</button>
      <button className="quiet" disabled={busy} onClick={() => sure ? onDelete() : setSure(true)}>{sure ? 'Точно удалить' : 'Удалить'}</button>
    </div>
    {near.length > 0 && <><h3>Похожие по смыслу</h3><NoteRows notes={near} onOpen={onOpen} onHover={onHover}/></>}
  </>;
}

export function NoteForm({note, busy, onSave, onDirty}) {
  const [title, setTitle] = useState(note?.title || ''), [body, setBody] = useState(note?.body || '');
  useEffect(() => { onDirty(title !== (note?.title || '') || body !== (note?.body || '')); }, [title, body, note]);
  return <form onSubmit={e => { e.preventDefault(); onSave({title: title.trim(), body: body.trim()}); }}>
    <label htmlFor="note-title">Название</label>
    <input id="note-title" className="input" autoFocus required maxLength={300} value={title} onChange={e => setTitle(e.target.value)}/>
    <label htmlFor="note-body">Текст</label>
    <textarea id="note-body" className="input" required maxLength={50000} value={body} onChange={e => setBody(e.target.value)}/>
    <button className="solid" disabled={busy || !title.trim() || !body.trim()}>{busy ? 'Сохраняю…' : 'Сохранить'}</button>
  </form>;
}

export function NoteList({notes, onOpen, onHover}) {
  const [filter, setFilter] = useState(''), f = filter.trim().toLowerCase();
  const shown = notes.filter(n => `${n.note_id} ${n.title} ${n.body}`.toLowerCase().includes(f));
  return <>
    <h2>Все заметки</h2>
    <input className="input" type="search" aria-label="Отобрать заметки" placeholder="Отобрать по буквам" value={filter} onChange={e => setFilter(e.target.value)}/>
    <p>{!notes.length ? 'Пока нет заметок. Создайте первую.' : f ? `Подошло: ${shown.length}` : 'Сначала недавно изменённые.'}</p>
    <NoteRows notes={shown} onOpen={onOpen} onHover={onHover}/>
  </>;
}

export function Constellation({name, notes, onOpen, onHover}) {
  return <>
    <h2>{name}</h2>
    <p>{plural(notes.length, 'заметка', 'заметки', 'заметок')} рядом друг с другом. Имя взято из слов, которые в них повторяются.</p>
    <NoteRows notes={notes} onOpen={onOpen} onHover={onHover}/>
  </>;
}
