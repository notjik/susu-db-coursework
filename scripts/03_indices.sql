DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_employees_staffing' AND n.nspname='public') THEN
        CREATE INDEX idx_employees_staffing ON employees(staffing_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_service_history_employee' AND n.nspname='public') THEN
        CREATE INDEX idx_service_history_employee ON service_history(employee_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_service_history_dates' AND n.nspname='public') THEN
        CREATE INDEX idx_service_history_dates ON service_history(start_date, end_date);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_rewards_employee' AND n.nspname='public') THEN
        CREATE INDEX idx_rewards_employee ON rewards_penalties(employee_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_qualifications_employee' AND n.nspname='public') THEN
        CREATE INDEX idx_qualifications_employee ON qualifications(employee_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_staffing_department' AND n.nspname='public') THEN
        CREATE INDEX idx_staffing_department ON staffing_table(department_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_staffing_division' AND n.nspname='public') THEN
        CREATE INDEX idx_staffing_division ON staffing_table(division_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relname='idx_divisions_department' AND n.nspname='public') THEN
        CREATE INDEX idx_divisions_department ON divisions(department_id);
    END IF;
END$$;