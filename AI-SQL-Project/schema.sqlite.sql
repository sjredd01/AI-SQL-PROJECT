
CREATE TABLE "Members"(
    "member_id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "first_name" TEXT NOT NULL,
    "last_name" TEXT NOT NULL,
    "birthday" TEXT NOT NULL,
    "date_joined" TEXT NOT NULL,
    "last_visit" TEXT NOT NULL,
    "gym_location" INTEGER NOT NULL
);
CREATE TABLE "Employees"(
    "id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "employee_id" INTEGER NOT NULL,
    "date_hired" TEXT NOT NULL,
    "pay_rate" INTEGER NOT NULL,
    "title" TEXT NOT NULL,
    "gym_location" INTEGER NOT NULL
);
CREATE TABLE "Gym"(
    "gym_location_id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "address" TEXT NOT NULL,
    "monthly_cost" INTEGER NOT NULL
);
CREATE TABLE "Machines"(
    "machine_id" TEXT NOT NULL,
    "gym_location_id" INTEGER NOT NULL,
    "is_broken" INTEGER NOT NULL,
    "need_replacement" INTEGER NOT NULL,
    "being_used" INTEGER NOT NULL,
    PRIMARY KEY("machine_id")
);
