// Окончания, которые отбрасываются при подсветке. Это упрощение: на выдачу оно не влияет,
// слова сравнивает PostgreSQL.
const ENDING = /(иями|ями|ами|ого|его|ому|ему|ыми|ими|ией|иям|иях|ешь|ишь|ете|ите|ает|яет|ают|яют|ала|али|ало|ить|ать|ять|еть|ться|тся|ую|юю|ая|яя|ое|ее|ые|ие|ый|ий|ой|ей|ом|ем|ам|ям|ах|ях|ов|ев|ых|их|ым|им|ою|ею|ия|ию|ии|ет|ют|ут|ат|ят|ил|ла|ли|ло|а|я|о|е|ы|и|у|ю|ь|й)$/;
const STOP = new Set('без более был была были было быть вам вас ведь весь вот все всех где даже для его если есть еще или как когда кто куда мне мой моя меня над надо нас наш них они она оно от под после потом при про раз сам себя так там тебя тем только том тут уже чем что чтобы эта эти это этот какой какая какое какие'.split(' '));

function root(word) {
  const w = word.toLowerCase().replace(/ё/g, 'е');
  if (w.length < 3 || STOP.has(w)) return '';
  const cut = w.replace(ENDING, '');
  return cut.length >= 3 ? cut : w;
}

export function highlight(text, query) {
  const roots = new Set((query.match(/[\p{L}\d]+/gu) || []).map(root).filter(Boolean));
  return text.split(/([\p{L}\d]+)/u).map((part, i) => ({part, hit: i % 2 === 1 && roots.has(root(part))}));
}

// Модель принимает до 256 токенов. На русском тексте выходит почти токен на букву,
// поэтому для поиска «от заметки» берётся её начало.
export function seedQuery(body) {
  const text = body.trim().replace(/\s+/g, ' ');
  if (text.length <= 250) return text;
  return text.slice(0, 250).replace(/\s\S*$/, '');
}

// У импортированных заметок название — обрезанное начало текста. Второй раз его не показываем.
export function ownTitle({title, body}) {
  return title && !body.startsWith(title.replace(/…$/, '')) ? title : '';
}

export function shortText(note, length = 90) {
  const text = ownTitle(note) || note.body;
  return text.length > length ? `${text.slice(0, length).replace(/[\s,.:;—]+\S*$/, '')}…` : text;
}

export function plural(n, one, few, many) {
  const tens = n % 100, units = n % 10;
  if (units === 1 && tens !== 11) return `${n} ${one}`;
  return `${n} ${units > 1 && units < 5 && (tens < 12 || tens > 14) ? few : many}`;
}
