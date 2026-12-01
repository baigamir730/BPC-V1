-- ============================================================================
-- Kenz EPM — Supabase (Postgres) schema  |  migration 0001
-- Paste this whole file into the Supabase SQL Editor and Run.
-- The FastAPI backend connects with the project's Postgres connection string
-- (service role / direct), so RLS is left disabled — the API is the only client.
-- ============================================================================
create schema if not exists kenz;
set search_path = kenz, public;

-- ---------------------------------------------------------------- identity ---
create table if not exists app_role (
    name             text primary key,
    permissions      jsonb not null default '{}'::jsonb,
    is_system        boolean not null default false,
    user_count       int not null default 0
);

create table if not exists app_user (
    id               text primary key,
    username         text unique not null,
    full_name        text,
    email            text,
    department       text,
    role             text references app_role(name),
    assigned_entities jsonb not null default '["ALL_ENTITIES"]'::jsonb,
    status           text not null default 'ACTIVE',
    mfa_enabled      boolean not null default false,
    must_change_password boolean not null default false,
    failed_attempts  int not null default 0,
    password_hash    text,                        -- PBKDF2-SHA256 in real system
    created_at       timestamptz default now(),
    last_login       timestamptz
);

create table if not exists app_session (
    id               text primary key,
    user_id          text references app_user(id),
    ip               text,
    token_prefix     text,
    started_at       timestamptz default now(),
    expires_at       timestamptz
);

create table if not exists security_policy (
    id               int primary key default 1,
    min_password_length int default 8,
    require_uppercase   boolean default true,
    require_number      boolean default true,
    require_special_char boolean default true,
    max_failed_login_attempts int default 5,
    session_timeout_minutes   int default 480,
    enforce_sod         boolean default true,
    allow_api_keys      boolean default true,
    require_admin_mfa   boolean default false,
    constraint single_row check (id = 1)
);

-- --------------------------------------------------------------- org model ---
create table if not exists currency (
    code             text primary key,
    name             text,
    symbol           text,
    role             text,
    is_base          boolean default false,
    decimals         int default 2,
    peg_to           text,
    fixed_peg_rate   numeric
);

create table if not exists entity (
    id               text primary key,
    code             text unique not null,
    name_en          text,
    name_ar          text,
    currency         text references currency(code),
    country          text,
    parent_code      text,
    consolidation_method text,        -- HOLDING | FULL | EQUITY
    ownership_pct    numeric,
    source_erp       text,
    is_active        boolean default true,
    first_consol_period text,
    divestiture_period  text
);

create table if not exists consol_group (
    code             text primary key,
    name             text,
    currency         text,
    standard         text,
    controller       text,
    status           text default 'ACTIVE_PRODUCTION'
);

create table if not exists group_member (
    group_code       text references consol_group(code) on delete cascade,
    entity_code      text references entity(code) on delete cascade,
    ownership_pct    numeric,
    primary key (group_code, entity_code)
);

create table if not exists fiscal_period (
    period_code      text primary key,            -- 2026.P09
    period_name      text,
    quarter          text,
    start_date       date,
    end_date         date,
    posting_cutoff   date,
    status           text default 'OPEN'          -- OPEN | CLOSED | FROZEN
);

create table if not exists version_scenario (
    code             text primary key,            -- ACTUAL | BUDGET_2026 ...
    name             text,
    category         text,
    fx_rate_link     text,
    cutoff_period    text
);

create table if not exists movement_flow (
    flow_code        text primary key,            -- F00 .. F99
    name_en          text,
    name_ar          text,
    rollforward_origin text,
    statement_impact text,
    cashflow_category text,
    fx_rate          text
);

-- ------------------------------------------------------- chart of accounts ---
create table if not exists account (               -- FS items / Group COA
    code             text primary key,
    name_en          text,
    name_ar          text,
    sac_type         text,                         -- AST LEQ EQT INC EXP
    statement        text,                         -- BALANCE_SHEET | INCOME_STATEMENT
    parent_code      text,
    order_seq        int,
    icp_required     boolean default false,
    flow_required    boolean default true,
    elim_target      text,
    zakat_relevance  text,
    normal_balance   text                          -- DEBIT | CREDIT
);

create table if not exists gl_mapping (
    id               bigserial primary key,
    entity_code      text references entity(code),
    local_gl         text,
    group_account    text references account(code),
    transform_expr   text
);

-- ----------------------------------------------------------------- facts -----
create table if not exists fx_rate (
    id               text primary key,
    from_currency    text,
    to_currency      text,
    year             int,
    period           text,
    closing_spot     numeric,
    period_average_ptd numeric,
    ytd_average      numeric,
    historical       numeric,
    is_pegged        boolean default false,
    source           text,
    quotation        text default 'DIRECT',
    last_updated     timestamptz
);

create table if not exists fx_setting (            -- single-row fx config
    id               int primary key default 1,
    config           jsonb not null,
    constraint fx_single_row check (id = 1)
);

-- raw trial balance facts (source of truth for a full rebuild)
create table if not exists trial_balance (
    id               bigserial primary key,
    entity_code      text references entity(code),
    account_code     text references account(code),
    flow_code        text references movement_flow(flow_code),
    year             int,
    period           text,
    amount_lc        numeric default 0,
    amount_sar       numeric default 0,
    version_code     text default 'ACTUAL'
);
create index if not exists ix_tb_period on trial_balance(year, period, entity_code);

-- materialized consolidated grid (what /api/grid returns)
create table if not exists grid_value (
    account_code     text references account(code),
    year             int,
    period           text,
    currency         text default 'SAR',
    local_amount     numeric default 0,
    fx_amount        numeric default 0,
    elim_amount      numeric default 0,
    consolidated_amount numeric default 0,
    entities         jsonb not null default '{}'::jsonb,   -- per-entity split
    primary key (account_code, year, period, currency)
);

-- ------------------------------------------------- intercompany & elim -------
create table if not exists icmr_match (
    id               bigserial primary key,
    year             int, period text,
    seller_entity    text, buyer_entity text, type text,
    seller_account   text, buyer_account text,
    seller_reported_sar numeric, buyer_reported_sar numeric,
    variance_sar     numeric, status text, ai_explanation text
);

create table if not exists elimination_rule (
    rule_id          text primary key,
    name             text,
    active           boolean default true,
    dr               text, cr text, clearing text,
    tolerance        numeric default 0
);

create table if not exists elimination_voucher (
    voucher_id       text primary key,
    year int, period text,
    rule_id          text references elimination_rule(rule_id),
    entities         text,
    debit numeric, credit numeric, status text
);

create table if not exists upii_item (
    upi_code         text primary key,
    year int, period text,
    buyer            text, seller text,
    ending_stock     numeric, margin_pct numeric, eliminated numeric,
    subsequent_rule  text
);

-- ---------------------------------------------------- journals (maker/checker)
create table if not exists journal (
    id               uuid primary key default gen_random_uuid(),
    journal_number   text unique,
    year int, period text,
    entity_code      text references entity(code),
    audit_layer      text default 'MAN_ADJ_GRP',
    currency         text default 'SAR',
    auto_reverse     boolean default false,
    status           text default 'PENDING_APPROVAL',
    maker            text, checker text,
    description      text,
    created_at       timestamptz default now()
);
create table if not exists journal_line (
    id               bigserial primary key,
    journal_id       uuid references journal(id) on delete cascade,
    account_code     text references account(code),
    debit numeric default 0, credit numeric default 0
);

-- -------------------------------------------------------------- validations --
create table if not exists validation_rule (
    rule_id          text primary key,
    name             text,
    rule_type        text,
    threshold        numeric default 0,
    formula          text,
    active           boolean default true
);

-- ------------------------------------------------------------- data locks ----
create table if not exists data_lock (
    entity_code      text references entity(code),
    year int, period text,
    milestone        text,                          -- or 'ENTITY'
    lock_state       text default 'OPEN',           -- OPEN RESTRICTED LOCKED
    primary key (entity_code, year, period, milestone)
);

-- --------------------------------------------------------------- workflows ---
create table if not exists workflow_template (
    id               text primary key,
    name text, name_ar text, category text, description text,
    is_active boolean default true, require_sod boolean default true
);
create table if not exists workflow_stage (
    id               bigserial primary key,
    template_id      text references workflow_template(id) on delete cascade,
    stage_id text, stage_order int, name text,
    assigned_role text, action_type text, sla_hours int,
    auto_gate text, require_comment boolean default false
);
create table if not exists workflow_instance (
    id               text primary key,
    template_id      text references workflow_template(id),
    status           text default 'IN_PROGRESS',
    current_stage    int default 1,
    title            text,
    created_at       timestamptz default now()
);

-- ------------------------------------------------- integration / dev hub -----
create table if not exists api_connector (
    id               text primary key,
    system           text, protocol text, auth text, endpoint text,
    status           text default 'CONFIGURED_STANDBY',
    last_check       timestamptz
);
create table if not exists api_key (
    id               text primary key,
    name text, prefix text, scope text,
    status text default 'ACTIVE', rate_limit_rpm int default 120,
    created_by text, created_at timestamptz default now()
);
create table if not exists webhook (
    id               text primary key,
    name text, url text, events jsonb default '[]'::jsonb,
    secret text, is_active boolean default true, last_status text default 'READY',
    last_triggered timestamptz
);

-- ----------------------------------------------------------- governance ------
create table if not exists audit_log (
    id               bigserial primary key,
    ts               timestamptz default now(),
    username text, role text, action text, module text, details text, status text
);
create table if not exists backup_snapshot (
    filename         text primary key,
    size_kb numeric, sha256 text, label text,
    created_at timestamptz default now()
);
create table if not exists tenant (
    id               text primary key,
    name text, is_default boolean default false,
    currency text, standard text, status text default 'ACTIVE'
);

-- ------------------------------------------------------------ zakat ----------
create table if not exists zakat_schedule (
    year int, period text,
    reference text, status text, currency text default 'SAR',
    consolidated_zakat_base numeric,
    estimated_zakat_hijri numeric, estimated_zakat_gregorian numeric,
    additions jsonb, deductions jsonb,
    primary key (year, period)
);

-- model workbench (dimensions / measures / mapping rules)
create table if not exists model_dimension (
    key text primary key, name text, pk text, members int
);
create table if not exists model_measure (
    measure_id text primary key, name text, mtype text, data_type text, aggregation text, formula text
);

-- done. Next: run 0002_seed.sql
