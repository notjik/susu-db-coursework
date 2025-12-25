-- Функции
CREATE OR REPLACE FUNCTION get_employee_service_history(emp_id INTEGER)
RETURNS TABLE (
    position_name VARCHAR,
    department_name VARCHAR,
    start_date DATE,
    change_reason service_reason,
    end_date DATE
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        p.name::varchar,
        COALESCE(d.name, dv.name)::varchar,
        sh.start_date,
        sh.reason::service_reason,
        sh.end_date
    FROM service_history sh
    JOIN positions p ON sh.position_id = p.position_id
    LEFT JOIN staffing_table st ON st.position_id = p.position_id
    LEFT JOIN departments d ON st.department_id = d.department_id
    LEFT JOIN divisions dv ON st.division_id = dv.division_id
    WHERE sh.employee_id = emp_id
    ORDER BY sh.start_date DESC;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_staffing_with_vacancies(dept_id INTEGER, target_date DATE DEFAULT CURRENT_DATE)
RETURNS TABLE (
    position_name VARCHAR,
    total_units INTEGER,
    occupied_units BIGINT,
    vacant_units BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT p.name, st.unit_count, COUNT(e.employee_id) AS occupied_units,
           st.unit_count - COUNT(e.employee_id) AS vacant_units
    FROM staffing_table st
    JOIN positions p ON st.position_id = p.position_id
    LEFT JOIN employees e ON st.staffing_id = e.staffing_id
    WHERE st.department_id = dept_id
      AND st.approval_date <= target_date
    GROUP BY p.name, st.unit_count, st.staffing_id
    ORDER BY p.name;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_department_employees(dept_id INTEGER)
RETURNS TABLE (
    employee_name VARCHAR,
    position_name VARCHAR,
    hire_date DATE,
    birth_year INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        (e.last_name || ' ' || e.first_name || ' ' || COALESCE(e.middle_name, ''))::varchar,
        p.name::varchar,
        e.hire_date,
        e.birth_year
    FROM employees e
    JOIN staffing_table st ON e.staffing_id = st.staffing_id
    JOIN positions p ON st.position_id = p.position_id
    WHERE st.department_id = dept_id
    ORDER BY e.last_name, e.first_name;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION calculate_employee_rewards_sum(
    emp_id INTEGER,
    reward_type reward_penalty_type DEFAULT NULL,
    start_date DATE DEFAULT NULL,
    end_date DATE DEFAULT NULL
)
RETURNS DECIMAL(10,2) AS $$
DECLARE total_sum DECIMAL(10,2);
BEGIN
    SELECT COALESCE(SUM(amount), 0) INTO total_sum
    FROM rewards_penalties
    WHERE employee_id = emp_id
      AND (reward_type IS NULL OR type = reward_type)
      AND (start_date IS NULL OR date >= start_date)
      AND (end_date IS NULL OR date <= end_date);
    RETURN total_sum;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_employee_qualifications(emp_id INTEGER)
RETURNS TABLE (
    education_type qualification_type,
    institution VARCHAR,
    specialty VARCHAR,
    completion_date DATE
) AS $$
BEGIN
    RETURN QUERY
    SELECT q.type::qualification_type, q.institution, q.specialty, q.completion_date
    FROM qualifications q
    WHERE q.employee_id = emp_id
    ORDER BY q.completion_date DESC;
END;
$$ LANGUAGE plpgsql;

-- Триггерные функции и триггеры
CREATE OR REPLACE FUNCTION add_service_history_on_hire()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO service_history (employee_id, position_id, start_date, reason)
    SELECT NEW.employee_id, st.position_id, NEW.hire_date, 'Прием на работу'
    FROM staffing_table st WHERE st.staffing_id = NEW.staffing_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_add_service_history ON employees;
CREATE TRIGGER trg_add_service_history
    AFTER INSERT ON employees
    FOR EACH ROW EXECUTE FUNCTION add_service_history_on_hire();

CREATE OR REPLACE FUNCTION check_staffing_capacity()
RETURNS TRIGGER AS $$
DECLARE occupied_count INTEGER; total_units INTEGER;
BEGIN
    SELECT COUNT(*) INTO occupied_count FROM employees WHERE staffing_id = NEW.staffing_id;
    SELECT unit_count INTO total_units FROM staffing_table WHERE staffing_id = NEW.staffing_id;
    IF occupied_count > total_units THEN
        RAISE EXCEPTION 'Превышено количество штатных единиц для данной должности';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_check_staffing_capacity ON employees;
CREATE TRIGGER trg_check_staffing_capacity
    AFTER INSERT OR UPDATE ON employees
    FOR EACH ROW EXECUTE FUNCTION check_staffing_capacity();

CREATE OR REPLACE FUNCTION update_modified_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.created_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_employees_modified ON employees;
CREATE TRIGGER trg_employees_modified
    BEFORE UPDATE ON employees
    FOR EACH ROW EXECUTE FUNCTION update_modified_timestamp();

CREATE OR REPLACE FUNCTION validate_service_dates()
RETURNS TRIGGER AS $$
DECLARE last_end_date DATE;
BEGIN
    SELECT end_date INTO last_end_date
    FROM service_history
    WHERE employee_id = NEW.employee_id
      AND history_id != COALESCE(NEW.history_id, -1)
    ORDER BY start_date DESC
    LIMIT 1;
    IF last_end_date IS NOT NULL AND NEW.start_date < last_end_date THEN
        RAISE EXCEPTION 'Дата начала не может быть раньше даты окончания предыдущей должности';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_validate_service_dates ON service_history;
CREATE TRIGGER trg_validate_service_dates
    BEFORE INSERT OR UPDATE ON service_history
    FOR EACH ROW EXECUTE FUNCTION validate_service_dates();