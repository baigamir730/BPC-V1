"""
Supabase/Postgres data-access layer for the Kenz EPM backend.

If env DATABASE_URL is set AND psycopg is importable, the API reads/writes the
Postgres database (your Supabase project). Otherwise DB.enabled is False and the
app falls back to the in-memory seed in app.py — so local dev needs no database.

DATABASE_URL example (Supabase → Project Settings → Database → Connection string,
"URI", use the pooler on port 6543 for serverless hosts):
  postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres
Set it in the host's environment (Render/Railway), never commit it.
"""
import os

class _DB:
    def __init__(self):
        self.url = os.environ.get("DATABASE_URL", "").strip()
        self.enabled = False
        self._psycopg = None
        self._dict_row = None
        if self.url:
            try:
                import psycopg
                from psycopg.rows import dict_row
                self._psycopg = psycopg
                self._dict_row = dict_row
                # smoke test
                with self._conn() as c:
                    c.execute("select 1")
                self.enabled = True
                print("[db] Supabase Postgres connected.")
            except Exception as e:
                print(f"[db] DATABASE_URL set but connection failed ({e}); using in-memory seed.")

    def _conn(self):
        # short-lived connection; search_path pinned to the kenz schema
        return self._psycopg.connect(self.url, row_factory=self._dict_row,
                                     autocommit=True, options="-c search_path=kenz,public")

    def q(self, sql, params=None):
        with self._conn() as c:
            cur = c.execute(sql, params or ())
            try: return cur.fetchall()
            except Exception: return []

    def q1(self, sql, params=None):
        rows = self.q(sql, params)
        return rows[0] if rows else None

    def exec(self, sql, params=None):
        with self._conn() as c:
            c.execute(sql, params or ())

    # ---- reads -------------------------------------------------------------
    def entities(self):
        return self.q("select id,code,name_en,name_ar,currency,country,parent_code,"
                      "consolidation_method,ownership_pct,source_erp,is_active,"
                      "first_consol_period,divestiture_period from entity order by code")
    def currencies(self):
        return self.q("select code,name,symbol,role,is_base,decimals,peg_to,fixed_peg_rate from currency")
    def fx_rates(self, year, period):
        return self.q("select id,from_currency,to_currency,year,period,closing_spot,"
                      "period_average_ptd,ytd_average,historical,is_pegged,source,quotation,"
                      "to_char(last_updated,'YYYY-MM-DD HH24:MI:SS') last_updated "
                      "from fx_rate where year=%s and period=%s order by from_currency", (year, period))
    def fx_config(self):
        r = self.q1("select config from fx_setting where id=1")
        return r["config"] if r else None
    def periods(self):
        return self.q("select period_code,period_name,quarter,"
                      "to_char(start_date,'YYYY-MM-DD') start_date,"
                      "to_char(end_date,'YYYY-MM-DD') end_date,"
                      "to_char(posting_cutoff,'YYYY-MM-DD') posting_cutoff,status "
                      "from fiscal_period order by period_code")
    def flows(self):
        return self.q("select flow_code,name_en,name_ar,rollforward_origin,statement_impact,"
                      "cashflow_category,fx_rate from movement_flow order by flow_code")
    def versions(self):
        return self.q("select code,name,category,fx_rate_link,cutoff_period from version_scenario")
    def groups(self):
        gs = self.q("select code,name,currency,standard,controller,status from consol_group")
        for g in gs:
            g["entities"] = self.q("select entity_code code, ownership_pct pct from group_member where group_code=%s", (g["code"],))
        return gs
    def accounts(self):
        return self.q("select code,name_en,name_ar,sac_type,statement,parent_code,order_seq,"
                      "icp_required,flow_required,elim_target,zakat_relevance,normal_balance "
                      "from account order by order_seq")
    def grid(self, year, period, currency, fx):
        rows = self.q("select g.account_code,a.name_en,a.name_ar,a.sac_type type,a.statement,"
                      "a.parent_code,a.order_seq,g.local_amount,g.fx_amount,g.elim_amount,"
                      "g.consolidated_amount,g.entities from grid_value g "
                      "join account a on a.code=g.account_code "
                      "where g.year=%s and g.period=%s and g.currency='SAR' order by a.order_seq",
                      (year, period))
        out = []
        for r in rows:
            scale = (lambda v: round(float(v)/fx, 2))
            ents = r["entities"] or {}
            out.append({"account_code":r["account_code"],"name_en":r["name_en"],"name_ar":r["name_ar"],
                "type":r["type"],"statement":r["statement"],"parent_code":r["parent_code"],"order_seq":r["order_seq"],
                "local_amount":scale(r["local_amount"]),"fx_amount":scale(r["fx_amount"]),
                "elim_amount":scale(r["elim_amount"]),"eliminations":scale(r["elim_amount"]),
                "consolidated_amount":scale(r["consolidated_amount"]),
                "entities":{k:round(float(v)/fx,2) for k,v in ents.items()},
                "presentation_currency":currency,"presentation_fx_rate":fx,"currency_decimals":2,
                "reporting_standard":"IFRS 10 / SOCPA"})
        return out
    def zakat(self, year, period):
        return self.q1("select year,period,reference,status,currency,consolidated_zakat_base,"
                       "estimated_zakat_hijri,estimated_zakat_gregorian,additions,deductions "
                       "from zakat_schedule where year=%s and period=%s", (year, period))
    def icmr(self):
        return self.q("select seller_entity,buyer_entity,type,seller_account,buyer_account,"
                      "seller_reported_sar,buyer_reported_sar,variance_sar,status,ai_explanation "
                      "from icmr_match order by id")
    def elim_rules(self):
        return self.q("select rule_id,name,active,dr,cr,clearing,tolerance from elimination_rule")
    def elim_vouchers(self):
        return self.q("select voucher_id,rule_id,entities,debit,credit,status from elimination_voucher order by voucher_id")
    def upii(self):
        return self.q("select upi_code,buyer,seller,ending_stock,margin_pct,eliminated,subsequent_rule rule from upii_item")
    def users(self):
        return self.q("select id,username,full_name,email,department,role,assigned_entities,status,mfa_enabled,"
                      "to_char(last_login,'YYYY-MM-DD HH24:MI:SS') last_login from app_user")
    def roles(self):
        rs = self.q("select name role,permissions,user_count from app_role")
        for r in rs: r["users"] = r.pop("user_count");
        return rs
    def wf_templates(self):
        ts = self.q("select id,name,name_ar,category,description,is_active,require_sod from workflow_template")
        for t in ts:
            t["stages"] = self.q("select stage_id,stage_order \"order\",name,assigned_role,action_type,"
                                 "sla_hours,auto_gate,require_comment from workflow_stage "
                                 "where template_id=%s order by stage_order", (t["id"],))
        return ts
    def locks(self):
        rows = self.q("select entity_code, lock_state from data_lock")
        return {r["entity_code"]: (r["lock_state"] != "OPEN") for r in rows}

    # ---- writes ------------------------------------------------------------
    def set_lock(self, entity_code, year, period, locked):
        state = "LOCKED" if locked else "OPEN"
        self.exec("insert into data_lock(entity_code,year,period,milestone,lock_state) "
                  "values(%s,%s,%s,'ENTITY',%s) on conflict(entity_code,year,period,milestone) "
                  "do update set lock_state=excluded.lock_state", (entity_code, year, period, state))
    def add_journal(self, j):
        self.exec("insert into journal(id,journal_number,year,period,entity_code,audit_layer,currency,"
                  "auto_reverse,status,maker,description) values"
                  "(%(id)s,%(journal_number)s,%(year)s,%(period)s,%(entity_code)s,%(audit_layer)s,"
                  "%(currency)s,%(auto_reverse)s,%(status)s,%(maker)s,%(description)s)", j)
        for ln in j["lines"]:
            self.exec("insert into journal_line(journal_id,account_code,debit,credit) values(%s,%s,%s,%s)",
                      (j["id"], ln.get("account_code"), ln.get("debit",0), ln.get("credit",0)))
    def journals(self, year, period):
        return self.q("select journal_number,year,period,entity_code,audit_layer,currency,status,maker,"
                      "description from journal where year=%s and period=%s order by created_at desc", (year, period))
    def add_key(self, k):
        self.exec("insert into api_key(id,name,prefix,scope,status,rate_limit_rpm,created_by) "
                  "values(%(id)s,%(name)s,%(prefix)s,%(scope)s,%(status)s,%(rate_limit_rpm)s,%(created_by)s)", k)
    def keys(self): return self.q("select id,name,prefix,scope,status,rate_limit_rpm,created_by from api_key")
    def del_key(self, kid): self.exec("delete from api_key where id=%s", (kid,))
    def add_webhook(self, w):
        self.exec("insert into webhook(id,name,url,events,secret,is_active,last_status) "
                  "values(%(id)s,%(name)s,%(url)s,%(events)s,%(secret)s,%(is_active)s,%(last_status)s)",
                  {**w, "events": __import__("json").dumps(w.get("events", []))})
    def webhooks(self): return self.q("select id,name,url,events,secret,is_active,last_status from webhook")
    def del_webhook(self, wid): self.exec("delete from webhook where id=%s", (wid,))

DB = _DB()
