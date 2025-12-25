-- Домены
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'year_of_birth') THEN
        CREATE DOMAIN year_of_birth AS INTEGER CHECK (VALUE >= 1900 AND VALUE <= 2010);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'positive_int') THEN
        CREATE DOMAIN positive_int AS INTEGER CHECK (VALUE > 0);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'money_amount') THEN
        CREATE DOMAIN money_amount AS DECIMAL(10, 2) CHECK (VALUE >= 0);
    END IF;
END$$;

-- Enum'ы
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'reward_penalty_type') THEN
        CREATE TYPE reward_penalty_type AS ENUM ('Поощрение','Взыскание');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'education_type') THEN
        CREATE TYPE education_type AS ENUM (
            'Высшее образование',
            'Среднее специальное',
            'Курсы повышения квалификации',
            'Профессиональная переподготовка',
            'Аспирантура'
        );
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'service_change_reason') THEN
        CREATE TYPE service_change_reason AS ENUM (
            'Прием на работу',
            'Перевод',
            'Повышение',
            'Понижение',
            'Увольнение'
        );
    END IF;
END$$;