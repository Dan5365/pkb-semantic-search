const messages = {
  service_unavailable: 'База или сервер поиска недоступны. Проверьте, что они запущены.',
  note_not_found: 'Этой заметки уже нет.',
  revision_conflict: 'Заметку уже изменили в другом окне. Скопируйте свой текст, закройте и откройте её заново.',
  'Text exceeds model token limit': 'Запрос слишком длинный для модели. Сократите его.',
};

export async function api(path, method = 'GET', body) {
  let response;
  try {
    response = await fetch(path, {
      method,
      headers: {'Content-Type': 'application/json'},
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new Error('Сервер не отвечает.');
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const code = data?.detail || data?.message;
    const error = new Error(messages[code] || code || `Ошибка сервера ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return data;
}

export const notePath = id => `/notes/${encodeURIComponent(id)}`;
