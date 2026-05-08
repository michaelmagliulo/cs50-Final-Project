CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    username TEXT NOT NULL,
    hash TEXT NOT NULL,
    borough TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cc (
    entry INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    date DATE NOT NULL,
    referred INT NOT NULL,
    withoutenc INT NOT NULL,
    twoplus INT NOT NULL,
    withoutnotes INT NOT NULL,
    assessmentSubmitted INT NOT NULL,
    hcbsReferralMade INT NOT NULL,
    h9conversion INT NOT NULL,
    SDE_RCA_Enrollments INT NOT NULL,
    borough TEXT NOT NULL,
    role TEXT NOT NULL,
    username TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS outreach (
    entry INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    date DATE NOT NULL,
    staff INT NOT NULL,
    duty INT NOT NULL,
    enc INT NOT NULL,
    enr INT NOT NULL,
    borough TEXT NOT NULL,
    role TEXT NOT NULL,
    username TEXT NOT NULL
);
