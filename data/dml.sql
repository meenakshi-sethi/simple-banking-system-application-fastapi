-- DML for Banking System
-- Seeds the accounts table with sample data

INSERT INTO accounts (name, email, balance, phone_number, account_type)
VALUES 
    ('Alice Johnson', 'alice.johnson@example.com', 5000.00, '555-0101', 'checking'),
    ('Bob Smith', 'bob.smith@example.com', 12500.50, '555-0102', 'savings'),
    ('Carol Williams', 'carol.williams@example.com', 750.25, NULL, 'checking')
ON CONFLICT (email) DO NOTHING;
