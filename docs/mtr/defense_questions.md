# Oral defense questions and answers

| Member | Question (English / Russian) | Answer (English / Russian) |
|---|---|---|
| Adilbekuly | Why PostgreSQL and pgvector? / Почему PostgreSQL и pgvector? | One database keeps text, vectors and transactions consistent. / Одна БД обеспечивает согласованность текста, векторов и транзакций. |
| Adilbekuly | Is FTS BM25? / FTS — это BM25? | We use Russian lexemes and ts_rank_cd cover density. / Используется ранжирование ts_rank_cd и русская нормализация. |
| Adilbekuly | How does RRF work? / Как работает RRF? | Sum 1/(60+rank) for each list where the note occurs. / Суммируем 1/(60+rank) для каждого списка с заметкой. |
| Adilbekuly | What if updating embeddings fails? / Что при сбое обновления embeddings? | The transaction rolls back. / Транзакция откатывается. |
| Tapishev | What is a chunk? / Что такое chunk? | A text segment of up to 192 tokens with 32 overlap. / Фрагмент до 192 токенов с перекрытием 32. |
| Tapishev | Why cosine? / Почему cosine? | It compares vector direction and works with normalized embeddings. / Сравнивает направление нормированных векторов. |
| Tapishev | Why local inference? / Почему локальная модель? | Notes stay on the machine; inference works with cached weights. / Заметки остаются на компьютере; используются локальные веса. |
| Tapishev | What if the model is unavailable? / Что при отказе модели? | Dense and hybrid return flagged sparse fallback; UI shows it. / Dense и hybrid возвращают явно обозначенный sparse fallback. |
| Yerkanat | Why dev and test? / Зачем dev и test? | Choose settings on dev, freeze them before held-out evaluation. / Настройка на dev, затем фиксация до финального test. |
| Yerkanat | What is MRR@10? / Что такое MRR@10? | Mean reciprocal rank of the first relevant result, or zero if absent. / Среднее обратного ранга первого релевантного результата, либо ноль. |
| Yerkanat | Are pilot labels independent? / Разметка независимая? | They are synthetic provisional labels; human review is pending. / Это предварительная синтетическая разметка; независимая проверка впереди. |
| Yerkanat | What does 33.33% mean? / Что значит 33,33%? | 112 verified baseline estimated hours divided by 336; not logged time. / 112 подтверждённых по результатам плановых часов из 336. |
| All | Are results final? / Результаты финальные? | They are development-only pilot results; test and final corpus remain pending. / Это пилот на dev; финальный корпус и test ещё впереди. |
