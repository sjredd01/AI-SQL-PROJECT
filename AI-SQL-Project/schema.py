"""SQL schema for the gym database.

This module stores the DDL as a string constant so `import schema` won't raise
syntax errors. It also provides small helpers to access or write the SQL.
"""

SCHEMA_SQL = """
CREATE TABLE `Members`(
    `member_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `first_name` TEXT NOT NULL,
    `last_name` TEXT NOT NULL,
    `birthday` DATE NOT NULL,
    `date_joined` DATETIME NOT NULL,
    `last_visit` DATETIME NOT NULL,
    `gym_location` BIGINT NOT NULL
);
CREATE TABLE `Employees`(
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `employee_id` BIGINT NOT NULL,
    `date_hired` DATETIME NOT NULL,
    `pay_rate` BIGINT NOT NULL,
    `title` ENUM('') NOT NULL,
    `gym_location` BIGINT NOT NULL
);
CREATE TABLE `Gym`(
    `gym_location_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `address` TEXT NOT NULL,
    `monthly_cost` BIGINT NOT NULL
);
CREATE TABLE `Machines`(
    `machine_id` TEXT NOT NULL,
    `gym_location_id` BIGINT NOT NULL,
    `is_broken` BOOLEAN NOT NULL,
    `need_replacement` BOOLEAN NOT NULL,
    `being_used` BOOLEAN NOT NULL,
    PRIMARY KEY(`machine_id`)
);
ALTER TABLE
    `Machines` ADD CONSTRAINT `machines_gym_location_id_foreign` FOREIGN KEY(`gym_location_id`) REFERENCES `Gym`(`gym_location_id`);
ALTER TABLE
    `Employees` ADD CONSTRAINT `employees_id_foreign` FOREIGN KEY(`id`) REFERENCES `Members`(`member_id`);
ALTER TABLE
    `Members` ADD CONSTRAINT `members_gym_location_foreign` FOREIGN KEY(`gym_location`) REFERENCES `Gym`(`gym_location_id`);
ALTER TABLE
    `Employees` ADD CONSTRAINT `employees_gym_location_foreign` FOREIGN KEY(`gym_location`) REFERENCES `Gym`(`gym_location_id`);
"""

from typing import List


def get_statements() -> List[str]:
    """Return the SQL statements as a list (split on semicolons).

    Statements are trimmed and any empty entries are removed.
    """
    parts = [s.strip() for s in SCHEMA_SQL.split(';')]
    return [p for p in parts if p]


def write_sql(path: str = 'schema.sql') -> None:
    """Write the SCHEMA_SQL to the given path.

    This is useful to generate a .sql file to run against your database.
    """
    with open(path, 'w', encoding='utf-8') as f:
        f.write(SCHEMA_SQL)


if __name__ == '__main__':
    stmts = get_statements()
    print(f'Loaded {len(stmts)} statements')
    write_sql('schema.sql')
    print('Wrote schema.sql')