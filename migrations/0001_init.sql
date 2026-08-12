-- Первая миграция: создаём таблицу записей.
--
-- Миграция — это шаг изменения структуры базы. Правило одно и оно жёсткое:
-- применённую миграцию НИКОГДА не редактируют. Нужно изменение — добавляют новый файл.
-- Иначе у вас и у сервера окажется разная база при одинаковом коде, и concurrency этого не простит.

CREATE TABLE IF NOT EXISTS bookings (
    id               SERIAL PRIMARY KEY,
    master_id        INTEGER      NOT NULL,
    service_id       INTEGER      NOT NULL,
    client_name      VARCHAR(100) NOT NULL,
    client_phone     VARCHAR(20)  NOT NULL,
    starts_at        TIMESTAMP    NOT NULL,
    duration_minutes INTEGER      NOT NULL CHECK (duration_minutes > 0),
    status           VARCHAR(20)  NOT NULL DEFAULT 'scheduled',
    created_at       TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- Индекс — как алфавитный указатель в книге: без него база просматривает все строки подряд.
-- На сотне записей разницы не видно, на сотне тысяч приложение «внезапно начинает тормозить».
CREATE INDEX IF NOT EXISTS idx_bookings_master_starts
    ON bookings (master_id, starts_at);
