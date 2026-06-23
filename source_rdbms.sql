CREATE TABLE IF NOT EXISTS staging_companies (
    company_id TEXT PRIMARY KEY,
    company_name TEXT,
    city TEXT
);

CREATE TABLE IF NOT EXISTS staging_clients (
    client_id INTEGER PRIMARY KEY,
    full_name TEXT,
    email_address TEXT,
    phone_number TEXT,
    company_id TEXT
);

INSERT OR REPLACE INTO staging_companies VALUES ('C01', 'Google', 'New York');
INSERT OR REPLACE INTO staging_companies VALUES ('C02', 'Google Inc.', 'N.Y.C.');
INSERT OR REPLACE INTO staging_companies VALUES ('C03', 'TechCorp', 'San Francisco');
INSERT OR REPLACE INTO staging_companies VALUES ('C04', 'StartUp Inc', 'Beijing');
INSERT OR REPLACE INTO staging_companies VALUES ('C05', 'Tech Corp', 'SF');
INSERT OR REPLACE INTO staging_companies VALUES ('C06', 'Innovate Ltd', 'Seattle');
INSERT OR REPLACE INTO staging_companies VALUES ('C07', 'Innovate', 'Seattle');
INSERT OR REPLACE INTO staging_companies VALUES ('C08', 'StartUp', 'Beijing');
INSERT OR REPLACE INTO staging_companies VALUES ('C09', 'Innovate', 'Seatlte');

INSERT OR REPLACE INTO staging_clients VALUES (1, 'Jonathon Smith', 'john.smith@google.com', '1-555-019-2834', 'C01');
INSERT OR REPLACE INTO staging_clients VALUES (2, 'John Smith', 'john.smith@google.com', NULL, 'C01');
INSERT OR REPLACE INTO staging_clients VALUES (3, 'marsha lee', 'm.lee@techcorp.io', '(555) 019-8822', 'C03');
INSERT OR REPLACE INTO staging_clients VALUES (4, 'ALICE WANG', 'alice.wang@startup.cn', '+1 555-014-9988', 'C04');
INSERT OR REPLACE INTO staging_clients VALUES (5, 'Marsha Lee', 'marsha.lee@techcorp.io', '5550198822', 'C05');
INSERT OR REPLACE INTO staging_clients VALUES (6, 'Robert ''Bob'' Chen', 'bob.chen@innovate.org', NULL, 'C06');
INSERT OR REPLACE INTO staging_clients VALUES (7, 'jon smith', 'jsmith@google.com', '555-019-2834', 'C02');
INSERT OR REPLACE INTO staging_clients VALUES (8, 'AliceWang', 'alice.wang@startup.cn', '555-014-9988', NULL);
INSERT OR REPLACE INTO staging_clients VALUES (9, 'Robert Chen', 'bchen@innovate.org', '555-012-3344', 'C07');
INSERT OR REPLACE INTO staging_clients VALUES (10, 'M. Lee', 'm.lee@techcorp.io', '555-019-8822', 'C03');
INSERT OR REPLACE INTO staging_clients VALUES (11, 'Jonathan Smith', 'john.smith@google.com', '5550192834', 'C01');
INSERT OR REPLACE INTO staging_clients VALUES (12, 'Bob Chen', 'bob.chen@innovate.org', '555-012-3344', 'C06');
INSERT OR REPLACE INTO staging_clients VALUES (13, 'Alice W.', 'allie.w@startup.cn', NULL, 'C08');
INSERT OR REPLACE INTO staging_clients VALUES (14, 'Jon Smith', NULL, '1-555-019-2834', 'C01');
INSERT OR REPLACE INTO staging_clients VALUES (15, 'Robert C.', 'bob.chen@innovate.org', '555-012-3344', 'C09');