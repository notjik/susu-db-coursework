-- Роли
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='employee_role') THEN CREATE ROLE employee_role; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='hr_specialist_role') THEN CREATE ROLE hr_specialist_role; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='admin_role') THEN CREATE ROLE admin_role; END IF;
END$$;

-- Базовые привилегии
GRANT CONNECT ON DATABASE postgres TO employee_role;
GRANT USAGE ON SCHEMA public TO employee_role;
GRANT CONNECT ON DATABASE postgres TO hr_specialist_role;
GRANT USAGE ON SCHEMA public TO hr_specialist_role;
GRANT CONNECT ON DATABASE postgres TO admin_role;
GRANT ALL PRIVILEGES ON SCHEMA public TO admin_role;

-- Таблицы/функции для employee_role
GRANT SELECT ON employees, service_history, rewards_penalties, qualifications, positions, departments, divisions TO employee_role;
GRANT EXECUTE ON FUNCTION get_employee_service_history(INTEGER), get_employee_qualifications(INTEGER) TO employee_role;

-- Таблицы/функции/последовательности для hr_specialist_role
GRANT SELECT ON ALL TABLES IN SCHEMA public TO hr_specialist_role;
GRANT INSERT, UPDATE ON employees TO hr_specialist_role;
GRANT INSERT, UPDATE ON service_history TO hr_specialist_role;
GRANT INSERT, UPDATE, DELETE ON rewards_penalties TO hr_specialist_role;
GRANT INSERT, UPDATE, DELETE ON qualifications TO hr_specialist_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO hr_specialist_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO hr_specialist_role;

-- Полный доступ админа
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin_role;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO admin_role;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO admin_role;

-- RLS
ALTER TABLE employees ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS employee_self_access ON employees;
DROP POLICY IF EXISTS hr_admin_full_access ON employees;
CREATE POLICY employee_self_access ON employees
    FOR SELECT TO employee_role
    USING (employee_id = current_setting('app.current_employee_id')::INTEGER);
CREATE POLICY hr_admin_full_access ON employees
    FOR ALL TO hr_specialist_role, admin_role
    USING (true);

ALTER TABLE service_history ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS employee_service_self_access ON service_history;
DROP POLICY IF EXISTS hr_admin_service_full_access ON service_history;
CREATE POLICY employee_service_self_access ON service_history
    FOR SELECT TO employee_role
    USING (employee_id = current_setting('app.current_employee_id')::INTEGER);
CREATE POLICY hr_admin_service_full_access ON service_history
    FOR ALL TO hr_specialist_role, admin_role
    USING (true);

-- Комментарии
COMMENT ON FUNCTION get_employee_service_history(INTEGER) IS 'Получить послужной список сотрудника';
COMMENT ON FUNCTION get_staffing_with_vacancies(INTEGER, DATE) IS 'Получить штатное расписание с отметкой вакансий';
COMMENT ON FUNCTION get_department_employees(INTEGER) IS 'Получить список сотрудников подразделения';