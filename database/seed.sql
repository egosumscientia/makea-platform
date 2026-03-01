CREATE EXTENSION IF NOT EXISTS pgcrypto;

INSERT INTO makeautomatic.roles (id, name, description)
VALUES
  (gen_random_uuid()::text, 'admin', 'Full access'),
  (gen_random_uuid()::text, 'technician', 'Operational and field access'),
  (gen_random_uuid()::text, 'viewer', 'Read-only dashboard access')
ON CONFLICT (name) DO NOTHING;
