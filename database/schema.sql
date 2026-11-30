CREATE TABLE IF NOT EXISTS leads (
 id INTEGER PRIMARY KEY, organization TEXT NOT NULL CHECK(length(trim(organization))>0),
 organization_type TEXT, contact_name TEXT, email TEXT, city TEXT, territory TEXT,
 product_interest TEXT, source TEXT, inquiry_text TEXT,
 intent INTEGER CHECK(intent BETWEEN 0 AND 100), product_fit INTEGER CHECK(product_fit BETWEEN 0 AND 100),
 engagement INTEGER CHECK(engagement BETWEEN 0 AND 100), business_potential INTEGER CHECK(business_potential BETWEEN 0 AND 100),
 score REAL CHECK(score BETWEEN 0 AND 100), priority TEXT CHECK(priority IN ('High','Medium','Low')),
 consent_status TEXT NOT NULL DEFAULT 'unknown' CHECK(consent_status IN ('unknown','verified','denied')),
 status TEXT NOT NULL DEFAULT 'New' CHECK(status IN ('New','Qualified','Assigned','Engaged','Proposal','Converted','Closed lost')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS representatives (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, territory TEXT NOT NULL, specialty TEXT NOT NULL, segment TEXT NOT NULL,
 capacity INTEGER NOT NULL CHECK(capacity>=0), available INTEGER NOT NULL DEFAULT 1 CHECK(available IN (0,1)),
 authorized INTEGER NOT NULL DEFAULT 0 CHECK(authorized IN (0,1))
);
CREATE TABLE IF NOT EXISTS assignments (
 id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE RESTRICT,
 rep_id INTEGER NOT NULL REFERENCES representatives(id) ON DELETE RESTRICT,
 match_score REAL CHECK(match_score BETWEEN 0 AND 100), reason TEXT,
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','ended')),
 assigned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, ended_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_assignment ON assignments(lead_id) WHERE status='active';
CREATE TABLE IF NOT EXISTS interactions (
 id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE RESTRICT,
 event_type TEXT NOT NULL, notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS opportunities (
 id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL UNIQUE REFERENCES leads(id) ON DELETE RESTRICT,
 stage TEXT NOT NULL DEFAULT 'New' CHECK(stage IN ('New','Qualified','Assigned','Engaged','Proposal','Converted','Closed lost')),
 estimated_value REAL CHECK(estimated_value>=0), follow_up_date TEXT, last_activity TEXT, closed_reason TEXT
);
CREATE TABLE IF NOT EXISTS compliance_logs (
 id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE RESTRICT,
 rep_id INTEGER REFERENCES representatives(id) ON DELETE RESTRICT, action TEXT NOT NULL,
 decision TEXT NOT NULL, reason TEXT, reviewed_by TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS notifications (
 id INTEGER PRIMARY KEY, lead_id INTEGER REFERENCES leads(id) ON DELETE RESTRICT,
 message TEXT NOT NULL, category TEXT NOT NULL, is_read INTEGER NOT NULL DEFAULT 0 CHECK(is_read IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS assignments_rep_status ON assignments(rep_id,status);
CREATE INDEX IF NOT EXISTS leads_status ON leads(status);
