"""Generate supabase/migrations/0002_seed.sql from the captured seed data."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from backend import seed
from backend.seed_grid import grid as build_grid
from backend import app as A   # module-level data: ICMR_MATCHES, ELIM_*, UPII, etc.

OUT = os.path.join(os.path.dirname(__file__), "supabase", "migrations", "0002_seed.sql")
buf = ["-- Kenz EPM seed data (generated). Run AFTER 0001_schema.sql.",
       "set search_path = kenz, public;", ""]

def val(v):
    if v is None: return "NULL"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, (dict, list)):
        return "'" + json.dumps(v, ensure_ascii=False).replace("'", "''") + "'::jsonb"
    return "'" + str(v).replace("'", "''") + "'"

def insert(table, cols, rows, conflict="DO NOTHING"):
    if not rows: return
    buf.append(f"insert into {table} ({', '.join(cols)}) values")
    lines = []
    for r in rows:
        lines.append("  (" + ", ".join(val(r.get(c)) for c in cols) + ")")
    buf.append(",\n".join(lines))
    buf.append(f"on conflict {conflict};\n")

# roles & users
insert("app_role", ["name","permissions","is_system","user_count"],
    [{"name":r["role"],"permissions":r["permissions"],"is_system":r["role"]=="Super Administrator","user_count":r["users"]} for r in A.ROLES],
    conflict="(name) do nothing")
insert("app_user", ["id","username","full_name","email","department","role","assigned_entities","status","mfa_enabled","last_login"],
    [{**u,"assigned_entities":u.get("assigned_entities",["ALL_ENTITIES"])} for u in A.USERS],
    conflict="(id) do nothing")
buf.append("insert into security_policy (id) values (1) on conflict (id) do nothing;\n")

# org model
insert("currency", ["code","name","symbol","role","is_base","decimals","peg_to","fixed_peg_rate"], seed.CURRENCIES, "(code) do nothing")
insert("entity", ["id","code","name_en","name_ar","currency","country","parent_code","consolidation_method","ownership_pct","source_erp","is_active","first_consol_period","divestiture_period"],
    [{**e,"parent_code":None} for e in seed.ENTITIES], "(id) do nothing")
# fix parent_code via entity id->code
id2code = {e["id"]:e["code"] for e in seed.ENTITIES}
for e in seed.ENTITIES:
    if e["parent_id"]:
        buf.append(f"update entity set parent_code = {val(id2code[e['parent_id']])} where code = {val(e['code'])};")
buf.append("")
insert("consol_group", ["code","name","currency","standard","controller","status"],
    [{k:g[k] for k in ("code","name","currency","standard","controller","status")} for g in seed.GROUPS], "(code) do nothing")
gm = [{"group_code":g["code"],"entity_code":m["code"],"ownership_pct":m["pct"]} for g in seed.GROUPS for m in g["entities"]]
insert("group_member", ["group_code","entity_code","ownership_pct"], gm, "(group_code,entity_code) do nothing")
insert("fiscal_period", ["period_code","period_name","quarter","start_date","end_date","posting_cutoff","status"], seed.PERIODS, "(period_code) do nothing")
insert("version_scenario", ["code","name","category","fx_rate_link","cutoff_period"], seed.VERSIONS, "(code) do nothing")
insert("movement_flow", ["flow_code","name_en","name_ar","rollforward_origin","statement_impact","cashflow_category","fx_rate"], seed.FLOWS, "(flow_code) do nothing")

# accounts + grid
rows = build_grid()
accts = [{"code":r["account_code"],"name_en":r["name_en"],"name_ar":r["name_ar"],"sac_type":r["type"],
          "statement":r["statement"],"parent_code":r["parent_code"],"order_seq":r["order_seq"],
          "icp_required":r["account_code"] in ("113000","212000","122000","420000","520000","720000"),
          "flow_required":True,"elim_target":r.get("elim_target"),"normal_balance":"DEBIT" if r["type"] in ("AST","EXP") else "CREDIT",
          "zakat_relevance":"ZAKAT_BASE_ADDITION" if r["account_code"] in ("221000","222000","310000","320000","330000") else ("DEDUCTIBLE_CAPITAL_ASSET" if r["account_code"] in ("121000","123000") else "NON_DEDUCTIBLE")} for r in rows]
insert("account", ["code","name_en","name_ar","sac_type","statement","parent_code","order_seq","icp_required","flow_required","elim_target","zakat_relevance","normal_balance"], accts, "(code) do nothing")
gv = [{"account_code":r["account_code"],"year":2026,"period":"P09","currency":"SAR",
       "local_amount":r["local_amount"],"fx_amount":r["fx_amount"],"elim_amount":r["elim_amount"],
       "consolidated_amount":r["consolidated_amount"],"entities":r["entities"]} for r in rows]
insert("grid_value", ["account_code","year","period","currency","local_amount","fx_amount","elim_amount","consolidated_amount","entities"], gv, "(account_code,year,period,currency) do nothing")

# fx
insert("fx_rate", ["id","from_currency","to_currency","year","period","closing_spot","period_average_ptd","ytd_average","historical","is_pegged","source","quotation","last_updated"], seed.FX_RATES, "(id) do nothing")
buf.append(f"insert into fx_setting (id, config) values (1, {val(seed.FX_CONFIG)}) on conflict (id) do nothing;\n")

# intercompany & elim
insert("icmr_match", ["year","period","seller_entity","buyer_entity","type","seller_account","buyer_account","seller_reported_sar","buyer_reported_sar","variance_sar","status","ai_explanation"],
    [{**m,"year":2026,"period":"P09"} for m in A.ICMR_MATCHES], "(id) do nothing")
insert("elimination_rule", ["rule_id","name","active","dr","cr","clearing","tolerance"], A.ELIM_RULES, "(rule_id) do nothing")
insert("elimination_voucher", ["voucher_id","year","period","rule_id","entities","debit","credit","status"],
    [{**v,"year":2026,"period":"P09"} for v in A.ELIM_VOUCHERS], "(voucher_id) do nothing")
insert("upii_item", ["upi_code","year","period","buyer","seller","ending_stock","margin_pct","eliminated","subsequent_rule"],
    [{**u,"year":2026,"period":"P09","subsequent_rule":u["rule"]} for u in A.UPII], "(upi_code) do nothing")

# validations
insert("validation_rule", ["rule_id","name","rule_type","threshold","formula","active"],
    [{"rule_id":v["rule_id"],"name":v["name"],"rule_type":"BUILTIN","threshold":v.get("variance",0),"formula":"","active":True} for v in A.VALIDATIONS], "(rule_id) do nothing")

# workflows
insert("workflow_template", ["id","name","name_ar","category","description","is_active","require_sod"],
    [{k:t[k] for k in ("id","name","name_ar","category","description","is_active","require_sod")} for t in A.WF_TEMPLATES], "(id) do nothing")
stages = []
for t in A.WF_TEMPLATES:
    for s in t["stages"]:
        stages.append({"template_id":t["id"],"stage_id":s["stage_id"],"stage_order":s["order"],"name":s["name"],
                       "assigned_role":s["assigned_role"],"action_type":s["action_type"],"sla_hours":s["sla_hours"],
                       "auto_gate":s["auto_gate"],"require_comment":s["require_comment"]})
insert("workflow_stage", ["template_id","stage_id","stage_order","name","assigned_role","action_type","sla_hours","auto_gate","require_comment"], stages, "DO NOTHING")

# connectors / tenant / zakat / model
connectors = A.api_connectors()["connectors"]
insert("api_connector", ["id","system","protocol","auth","endpoint","status"], connectors, "(id) do nothing")
insert("tenant", ["id","name","is_default","currency","standard","status"],
    [{"id":"TEN-001","name":"Kenz EPM Primary Holding Group","is_default":True,"currency":"SAR","standard":"IFRS 10 / SOCPA / ZATCA","status":"ACTIVE"}], "(id) do nothing")
z = A.zakat(period="P09", year=2026)
insert("zakat_schedule", ["year","period","reference","status","currency","consolidated_zakat_base","estimated_zakat_hijri","estimated_zakat_gregorian","additions","deductions"],
    [{"year":2026,"period":"P09","reference":z["reference"],"status":z["status"],"currency":"SAR",
      "consolidated_zakat_base":z["consolidated_zakat_base_sar"],"estimated_zakat_hijri":z["estimated_zakat_due_hijri_sar"],
      "estimated_zakat_gregorian":z["estimated_zakat_due_gregorian_sar"],"additions":z["additions"],"deductions":z["deductions"]}], "(year,period) do nothing")
insert("model_dimension", ["key","name","pk","members"], A.dims_catalog()["dimensions"], "(key) do nothing")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(buf))
print("wrote", OUT, "-", len(buf), "statements blocks")
