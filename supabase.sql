create table if not exists public.aviator_rounds (id bigint generated always as identity primary key, multiplier numeric not null check (multiplier >= 1), created_at timestamptz not null default now());
alter table public.aviator_rounds enable row level security;
revoke all on public.aviator_rounds from anon, authenticated;
grant select, insert on public.aviator_rounds to service_role;
grant usage, select on sequence public.aviator_rounds_id_seq to service_role;
