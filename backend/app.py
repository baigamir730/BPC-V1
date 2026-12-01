"""
Kenz EPM — LOCAL REPLICA backend (FastAPI + SQLite-style in-memory seed).

Faithfully reproduces the live API contract of kenzepm.kenzaihub.io (release 3.5.0)
against locally-seeded demo data, and serves the original compiled React frontend so
the full UI runs offline against this backend.

Run:  python -m uvicorn backend.app:app --port 8800 --reload
Open: http://localhost:8800
Login with any username/password (replica accepts all; mirrors the demo admin).

NOTE: DuckDB is blocked by this machine's Application Control policy, so this replica
uses plain Python data structures. Swap in DuckDB/SQLite where the policy allows.
"""
import os, json, uuid, datetime, copy
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from . import seed
from .seed_grid import grid as build_grid
from .db import DB   # Supabase Postgres layer (falls back to seed if no DATABASE_URL)

app = FastAPI(title="Kenz EPM Financial Consolidation & Governance Engine (Replica)", version="3.5.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

FRONTEND = os.path.join(os.path.dirname(__file__), "..", "frontend")
NOW = lambda: datetime.datetime.utcnow().isoformat()

# ---- tiny in-memory mutable store (so CRUD / create round-trips) -------------
STORE = {"api_keys": [], "webhooks": [], "wf_instances": [], "journals": [],
         "fs_items_extra": [], "locks": {}, "backups": list(seed.__dict__.get("BACKUPS", []))}

# ---------------------------------------------------------------- AUTH --------
PERMISSIONS = {k: True for k in [
    "can_view_reports","can_release_data","can_run_fx","can_resolve_ic_disputes",
    "can_post_eliminations","can_run_coi","can_approve_journals","can_lock_period",
    "can_export_zatca_xbrl","can_modify_models","can_manage_workflows",
    "can_manage_erp_integrations","can_manage_api_keys","can_manage_users"]}
ADMIN_USER = {"id":"USR-001","username":"admin","full_name":"System Administrator",
    "email":"admin@kenzepm.local","department":"Group Administration","role":"Super Administrator",
    "assigned_entities":["ALL_ENTITIES"],"status":"ACTIVE","mfa_enabled":False,
    "must_change_password":False,"failed_attempts":0,"created_at":"2026-11-25 13:25:17",
    "last_login":NOW(),"locked_until":None}

@app.post("/api/auth/login")
async def login(req: Request):
    body = await _json(req)
    return {"status":"SUCCESS","token":"kenz_tok_replica_"+uuid.uuid4().hex[:24],
            "user":ADMIN_USER,"permissions":PERMISSIONS}

@app.get("/api/auth/me")
def auth_me():
    return {"user":ADMIN_USER,"permissions":PERMISSIONS}

@app.post("/api/auth/logout")
def logout(): return {"status":"SUCCESS"}
@app.get("/api/auth/sso/config")
def sso_cfg(): return {"enabled":False,"provider":"Microsoft Entra ID","pkce":"S256"}

@app.get("/api/health")
def health():
    return {"status":"HEALTHY","service":"Kenz EPM Financial Consolidation & Governance Engine (Replica)",
            "version":"3.5.0","standard":"IFRS 10 / IAS 21 / IFRS 3 / SOCPA / ZATCA","presentation_currency":"SAR"}

# ------------------------------------------------------------- REFERENCE ------
@app.get("/api/entities")
def entities(): return DB.entities() if DB.enabled else seed.ENTITIES
@app.get("/api/setup/periods")
def periods(): return {"periods": DB.periods() if DB.enabled else seed.PERIODS}
@app.get("/api/setup/groups")
def groups():
    gs = DB.groups() if DB.enabled else seed.GROUPS
    out = []
    for g in gs:
        ents = g.get("entities", [])
        norm = [{"code":(e.get("code") or e.get("entity_code")),
                 "entity_code":(e.get("code") or e.get("entity_code")),
                 "ownership_pct":(e.get("ownership_pct") if "ownership_pct" in e else e.get("pct"))} for e in ents]
        out.append({**g, "group_code":g.get("code"), "accounting_standard":g.get("standard"),
                    "controller_name":g.get("controller"), "group_controller":g.get("controller"),
                    "entities":norm, "assigned_entities":norm, "entities_assigned":norm,
                    "entity_assignments":norm, "entity_count":len(norm)})
    return {"groups": out}
@app.get("/api/setup/entities")
def setup_entities():
    ents = DB.entities() if DB.enabled else seed.ENTITIES
    return {"entities": ents}
@app.get("/api/setup/flows")
def flows(): return {"flows": DB.flows() if DB.enabled else seed.FLOWS}
@app.get("/api/setup/currencies")
def setup_currencies(): return {"currencies": DB.currencies() if DB.enabled else seed.CURRENCIES}
@app.get("/api/setup/versions")
def versions(): return {"versions": DB.versions() if DB.enabled else seed.VERSIONS}
@app.get("/api/fx/config")
def fx_config(): return (DB.fx_config() if DB.enabled else None) or seed.FX_CONFIG
@app.get("/api/fx/currencies")
def fx_currencies(): return {"currencies": DB.currencies() if DB.enabled else seed.CURRENCIES}
@app.get("/api/fx/rates")
def fx_rates(year: int = 2026, period: str = "P09"):
    rates = DB.fx_rates(year, period) if DB.enabled else seed.FX_RATES
    return {"year": year, "period": period, "rates": rates or seed.FX_RATES}

def _fs_items():
    items = []
    for r in build_grid():
        items.append({"code":r["account_code"],"name_en":r["name_en"],"name_ar":r["name_ar"],
            "sac_type":r["type"],"statement":r["statement"],"parent_code":r["parent_code"],
            "icp_required": r["account_code"] in ("113000","212000","122000","420000","520000","720000"),
            "flow_required": True,
            "elim_target": {"113000":"212000","212000":"113000","122000":"310000","420000":"520000","520000":"420000","720000":"330000"}.get(r["account_code"]),
            "zakat_relevance":"ZAKAT_BASE_ADDITION" if r["account_code"] in ("221000","222000","310000","320000","330000") else ("DEDUCTIBLE_CAPITAL_ASSET" if r["account_code"] in ("121000","123000") else "NON_DEDUCTIBLE"),
            "normal_balance":"DEBIT" if r["type"] in ("AST","EXP") else "CREDIT"})
    return items + STORE["fs_items_extra"]

@app.get("/api/setup/fs-items")
def fs_items(): return {"fs_items": _fs_items()}

@app.get("/api/setup/dimensions-catalog")
def dims_catalog():
    return {"dimensions":[
        {"key":"dim_entity","name":"Legal Entity & Scope","pk":"code","members":5},
        {"key":"dim_account","name":"Chart of Accounts","pk":"code","members":18},
        {"key":"dim_icp","name":"Intercompany Partner","pk":"icp_code","members":6},
        {"key":"dim_flow","name":"Movement & Cash Flow","pk":"flow_code","members":5},
        {"key":"dim_audit_layer","name":"Audit Layer & Origin","pk":"layer_code","members":6},
        {"key":"dim_time","name":"Fiscal Time & Period","pk":"period_code","members":14}]}

# --------------------------------------------------------------- GRID ---------
_CUR_FX = {"SAR":1.0,"USD":3.75}
@app.get("/api/grid")
def grid(period: str="P09", year: int=2026, currency: str="SAR"):
    fx = _CUR_FX.get(currency, 1.0)
    if DB.enabled:
        rows = DB.grid(year, period, currency, fx)
        if rows: return rows
    return build_grid(currency, fx)

@app.get("/api/grid/drilldown")
def drilldown(account_code: str="123000", entity_code: str="ALL", year: int=2026, period: str="P09", currency: str="SAR"):
    return {"account_code":account_code,"entity_code":entity_code,
        "translated_tie_out_sar":10905647.22,
        "lines":[
            {"line_id":str(uuid.uuid4()),"source_erp":"SAP S/4HANA Cloud","batch":"BATCH-2026-P09-KENZ_HOLDING","voucher":"VOUCH-"+uuid.uuid4().hex[:8],"date":"2026-09-30","icp_partner":"KENZ_INDIA","debit":5932622.22,"credit":0,"gl_ref":"GL-5501"},
            {"line_id":str(uuid.uuid4()),"source_erp":"Oracle Fusion","batch":"BATCH-2026-P09-SA_HOLDING","voucher":"VOUCH-"+uuid.uuid4().hex[:8],"date":"2026-09-30","icp_partner":"DXB_TECH","debit":4973025.00,"credit":0,"gl_ref":"GL-5502"}]}

@app.get("/api/grid/consolidating")
def grid_consolidating(period: str="P09", year: int=2026, currency: str="SAR"):
    return {"delta":0.0,"entities":seed.ENTITY_CODES,"rows":build_grid(currency,_CUR_FX.get(currency,1.0))}
@app.get("/api/grid/comparative")
def grid_comparative(period: str="P09", compare: str="P08", year: int=2026, currency: str="SAR"):
    return {"current":period,"compare":compare,"rows":build_grid(currency,_CUR_FX.get(currency,1.0))}
@app.get("/api/grid/export")
def grid_export(): return {"status":"EXPORT_READY","format":"xlsx","note":"replica stub"}

# --------------------------------------------------------- DASHBOARD ----------
KPIS = {"consolidated_revenue":123058200.29,"consolidated_net_income":25966808.04,
    "group_attributable_net_income":25966808.04,"gross_profit":61473644.98,"ebitda_approx":26867300.54,
    "consolidated_total_assets":236873547.32,"consolidated_total_liabilities":65853000.00,
    "consolidated_total_equity":171020547.32,"balance_sheet_delta":0.00,"statutory_goodwill":10905647.22,
    "nci_equity":5945217.50,"cta_reserve":24477.78,"zakat_base":109273400.45,"estimated_zakat_due":2796550.58,
    "eliminated_ic_volume":7869444.10,"ic_total_variance":55140.34,"validations_passed":5,"validations_total":6}
CLOSE_LIFECYCLE = {"close_progress_pct":96,"completed_tasks":46,"total_tasks":48,"entities_submitted":8,
    "entities_certified":6,"entities_locked":0,"total_entities":8,"ic_reconciled_pct":80,
    "open_variances":3,"pending_journals":1}
def _blk(sev, code, msg):
    return {"severity":sev,"level":sev,"type":code,"code":code,"title":code,
            "text":msg,"message":msg,"detail":msg,"description":msg}
BLOCKERS = [
    _blk("warning","IC_TIMING","JED_LOGISTICS <-> DXB_TECH: IC timing variance of 2,570.00 SAR within tolerance."),
    _blk("critical","IC_DISPUTE","KENZ_HOLDING <-> KENZ_UAE: IC dispute of 50,000.34 SAR exceeds tolerance (TRADE_RECEIVABLE_PAYABLE)."),
    _blk("warning","JRN_PENDING","Group Finance: 1 manual top-side journal(s) awaiting independent Checker approval."),
    _blk("warning","VAL_IC_BS_ELIM","Validation VAL_IC_BS_ELIM (WARNING): 113000 IC Receivables Residual 50,000.34 remains on Consolidated BS."),
    _blk("info","CUTOFF","Cutoff: 2026.P09 (Sep 30, 23:59 GMT)")]
VALIDATIONS = [
    {"rule_id":"VAL_BS_ZERO","rule_name":"Balance Sheet Zero Equilibrium Check","name":"Balance Sheet Zero Equilibrium Check","category":"STATUTORY_FINANCIAL_EQUILIBRIUM","status":"PASSED","result":"PASSED","formula":"Total Assets + Total Liabilities + Total Equity = 0.00","detail":"Assets: 236,873,547.32 | Liabilities: 65,853,000.00 | Equity: 171,020,547.32 | Delta: 0.00","description":"Zero-sum statutory equilibrium","variance":0.0},
    {"rule_id":"VAL_IC_BALANCE","rule_name":"Intercompany Revenue/COGS Elimination & Clearing Tolerance","name":"Intercompany Revenue/COGS Elimination","category":"INTERCOMPANY_MATCHING","status":"PASSED","result":"PASSED","formula":"Consolidated 420000 = 0.00 AND 520000 = 0.00 AND ABS(Clearing 710000) < Tolerance","detail":"420000 Residual: 0.00 | 520000 Residual: 0.00 | Clearing 710000 Magnitude: 2,570.00","description":"IC revenue/COGS elimination","variance":2570.00},
    {"rule_id":"VAL_COI_EQUITY","rule_name":"IFRS 10 Investment Elimination, Goodwill & NCI Balance Check","name":"IFRS 10 Investment Elim / Goodwill / NCI","category":"CONSOLIDATION_OF_INVESTMENTS","status":"PASSED","result":"PASSED","formula":"Subsidiary 122000 Eliminated = 0.00 AND SUM(SYS_COI) = 0.00","detail":"122000 Carrying/Residual: 0.00 | Goodwill: 10,905,647.22","description":"Consolidation of investments","variance":0.0},
    {"rule_id":"VAL_FX_CTA","rule_name":"IAS 21 CTA Reconciliation","name":"IAS 21 CTA Reconciliation","category":"FX_TRANSLATION","status":"PASSED","result":"PASSED","formula":"CTA Reserve (340000) ties to translation delta","detail":"CTA Reserve: 24,477.78 SAR","description":"IAS 21 foreign exchange CTA","variance":0.0},
    {"rule_id":"VAL_ZAKAT","rule_name":"ZATCA Zakat Base Integrity","name":"ZATCA Zakat Base Integrity","category":"STATUTORY_TAXATION","status":"PASSED","result":"PASSED","formula":"Zakat Base = Additions - Deductions","detail":"Zakat Base: 109,273,400.45 SAR","description":"ZATCA zakat base","variance":0.0},
    {"rule_id":"VAL_IC_BS_ELIM","rule_name":"Intercompany Balance Sheet Residual","name":"IC Balance Sheet Residual","category":"INTERCOMPANY_MATCHING","status":"WARNING","result":"WARNING","formula":"113000 IC Receivables Residual = 0 AND 212000 IC Payables Residual = 0","detail":"113000 IC Receivables Residual: 50,000.34 | 212000 IC Payables Residual: 0.00 (Unresolved ICMR dispute remains on Consolidated BS!)","description":"IC balance-sheet residual","variance":50000.34}]

@app.get("/api/dashboard/summary")
def dashboard(period: str="P09", year: int=2026, currency: str="SAR"):
    fx = _CUR_FX.get(currency,1.0)
    k = {kk:(round(vv/fx,2) if isinstance(vv,(int,float)) and kk not in ("validations_passed","validations_total") else vv) for kk,vv in KPIS.items()}
    return {"period":period,"year":year,"currency":currency,"presentation_fx_rate":fx,
            "close_lifecycle":CLOSE_LIFECYCLE,"kpis":k,"blockers":BLOCKERS,"validations":VALIDATIONS}

@app.get("/api/validations")
def validations():
    return {"status":"WARNINGS_PRESENT","passed_rules":5,"total_rules_evaluated":6,
            "passed":5,"total":6,"statutory_goodwill":10905647.22,
            "validations":VALIDATIONS,"rules":VALIDATIONS}
@app.get("/api/coi/details")
def coi_details():
    return {"investments_eliminated":71250000.00,"statutory_goodwill":10905647.22,
        "balance_sheet_nci":5945217.50,"pl_nci_share":900492.50,
        "subsidiaries":[
            {"entity":"DXB_TECH","ownership":75,"nci":25,"investment_cost":7500000,"net_identifiable_assets":3369300,"group_share":2526975,"goodwill":4973025,"nci_equity":987817.5,"status":"IFRS 10 Post"},
            {"entity":"JED_LOGISTICS","ownership":80,"nci":20,"investment_cost":12000000,"net_identifiable_assets":16150000,"group_share":12920000,"goodwill":0,"nci_equity":4005000,"status":"IFRS 10 Post"},
            {"entity":"KENZ_INDIA","ownership":80,"nci":20,"investment_cost":10000000,"net_identifiable_assets":4950000,"group_share":3960000,"goodwill":5932622.22,"nci_equity":952400,"status":"IFRS 10 Post"}]}

# ----------------------------------------------------------- MONITOR ----------
def _monitor_rows():
    st = lambda e: ("WARNING" if e in ("KENZ_HOLDING","KENZ_UAE") else "COMPLETED")
    locks = DB.locks() if DB.enabled else STORE["locks"]
    ents = DB.entities() if DB.enabled else seed.ENTITIES
    rows=[]
    for e in ents:
        c=e["code"]
        rows.append({"entity_code":c,"name_en":e["name_en"],"name_ar":e["name_ar"],"currency":e["currency"],
            "ownership_pct":e["ownership_pct"],"consolidation_method":e["consolidation_method"],"source_erp":e["source_erp"],
            "data_release":"COMPLETED","fx_translation":"COMPLETED",
            "ic_matching":("VARIANCE" if c in ("KENZ_HOLDING","KENZ_UAE") else "COMPLETED"),
            "eliminations":"COMPLETED","coi_nci":"COMPLETED","zakat_sched":"COMPLETED",
            "overall_status":st(c),"is_locked":locks.get(c,False)})
    return rows
@app.get("/api/monitor")
def monitor(): return _monitor_rows()
@app.get("/api/erp/status")
def erp_status():
    return {"mode":"STANDALONE","external_erp_count":0,"connectors":[
        {"name":"SAP S/4HANA Cloud (RISE with SAP)","status":"CONNECTED_HEALTHY","endpoint":None,"last_sync":None},
        {"name":"Oracle Fusion Cloud Financials","status":"CONNECTED_HEALTHY","endpoint":None,"last_sync":None},
        {"name":"Oracle E-Business Suite (EBS R12.2)","status":"CONNECTED_HEALTHY","endpoint":None,"last_sync":None},
        {"name":"Oracle Fusion Cloud Financials (GL)","status":"CONFIGURED_STANDBY","endpoint":None,"last_sync":None},
        {"name":"SAP S/4HANA Cloud (RISE with SAP)","status":"CONFIGURED_STANDBY","endpoint":None,"last_sync":None}]}

# -------------------------------------------------------------- ICMR ----------
def _m(se,be,ty,sa,ba,sr,br,v,st,ai):
    return {"seller_entity":se,"buyer_entity":be,"type":ty,"seller_account":sa,"buyer_account":ba,
            "seller_reported_sar":sr,"buyer_reported_sar":br,"variance_sar":v,"status":st,"match_status":st,"ai_explanation":ai}
ICMR_MATCHES = [
    _m("JED_LOGISTICS","DXB_TECH","TRADE_RECEIVABLE_PAYABLE","113000","212000",850000.00,847430.00,2570.00,"VARIANCE_WITHIN_TOLERANCE","COMMERCIAL_TIMING_VARIANCE within group tolerance (5,000). Auto-cleared to Account 710000."),
    _m("KENZ_HOLDING","KENZ_UAE","TRADE_RECEIVABLE_PAYABLE","113000","212000",1000000.00,949999.66,50000.34,"DISPUTED","Disputed variance of 50,000.34 SAR exceeds tolerance (TRADE_RECEIVABLE_PAYABLE)."),
    _m("SA_HOLDING","RYD_TRADING","LOAN_RECEIVABLE","113000","212000",4500000.00,4500000.00,0.00,"MATCHED","Perfect match (4,500,000.00 SAR). Bilateral AR/AP verified from source ledgers."),
    _m("JED_LOGISTICS","DXB_TECH","TRADE_REVENUE_COGS","420000","520000",850000.00,847430.00,2570.00,"VARIANCE_WITHIN_TOLERANCE","Reconciled at IAS 21 Average rate; variance 2,570.00 SAR."),
    _m("KENZ_INDIA","KENZ_UAE","TRADE_REVENUE_COGS","420000","520000",494444.44,494444.44,0.00,"MATCHED","Reconciled at IAS 21 Average rate; variance 0.00 SAR.")]
@app.get("/api/icmr")
def icmr(period: str="P09", year: int=2026):
    # static reference data — served from the enriched constants (DB table holds base cols only)
    return {"status":"WARNINGS_PRESENT","currency":"SAR","pairs_reconciled":2,"disputed_pairs":1,
        "total_variance_sar":55140.34,"tolerance_limit_sar":5000.00,"matches":ICMR_MATCHES}

# ------------------------------------------------------- ELIMINATIONS ---------
def _v(vid,rule,se,be,dra,cra,amt,status):
    return {"voucher_id":vid,"rule_id":rule,"seller_entity":se,"buyer_entity":be,
            "entities":f"{se} <-> {be}","debit_account":dra,"credit_account":cra,
            "debit_amount_sar":amt,"credit_amount_sar":amt,"debit_amount":amt,"credit_amount":amt,
            "debit":amt,"credit":amt,"status":status}
ELIM_VOUCHERS = [
    _v("ELIM-2026-P09-001","RULE_ELIM_AR_AP","JED_LOGISTICS","DXB_TECH","212000","113000",850000.00,"POSTED_BALANCED_AUTO_CLEARED"),
    _v("ELIM-2026-P09-002","RULE_ELIM_AR_AP","KENZ_HOLDING","KENZ_UAE","212000","113000",949999.66,"POSTED_MATCHED_PORTION_DISPUTED_VARIANCE"),
    _v("ELIM-2026-P09-003","RULE_ELIM_LOANS","SA_HOLDING","RYD_TRADING","212000","113000",4500000.00,"POSTED_BALANCED"),
    _v("ELIM-2026-P09-004","RULE_ELIM_REV_COGS","JED_LOGISTICS","DXB_TECH","420000","520000",850000.00,"POSTED_BALANCED_AUTO_CLEARED"),
    _v("ELIM-2026-P09-005","RULE_ELIM_REV_COGS","KENZ_INDIA","KENZ_UAE","420000","520000",494444.44,"POSTED_BALANCED"),
    _v("ELIM-2026-P09-006","RULE_ELIM_UPII","JED_LOGISTICS","RYD_TRADING","510000","114000",125000.00,"POSTED_BALANCED"),
    _v("ELIM-2026-P09-007","RULE_ELIM_UPII","KENZ_INDIA","KENZ_UAE","510000","114000",100000.00,"POSTED_BALANCED")]
def _er(rid,name,dr,cr,clearing,tol):
    return {"rule_id":rid,"rule_name":name,"name":name,"active":True,"is_active":True,
            "dr":dr,"cr":cr,"debit_account":dr,"credit_account":cr,"clearing_account":clearing,
            "clearing":clearing,"tolerance":tol,"tolerance_sar":tol,"description":name}
ELIM_RULES = [
    _er("RULE_ELIM_AR_AP","Intercompany Trade Payables & Receivables Elimination","212000","113000","710000",5000.00),
    _er("RULE_ELIM_REV_COGS","Intercompany Revenue & Cost of Sales Elimination","420000","520000","710000",5000.00),
    _er("RULE_ELIM_LOANS","Intercompany Bilateral Financing & Loan Elimination","212000","113000","710000",0.00),
    _er("RULE_ELIM_UPII","Unrealized Profit in Ending Inventory & Fixed Assets (UPII)","510000","114000",None,0.00),
    _er("RULE_ELIM_DIVIDENDS","Intercompany Dividend Income & Distribution Elimination","720000","330000",None,0.00)]
def _u(code,buyer,seller,stock,margin,elim):
    return {"upi_code":code,"buyer":buyer,"seller":seller,"holding_affiliate":buyer,"supplying_affiliate":seller,
            "ending_stock":stock,"ending_stock_val_sar":stock,"margin_pct":margin,"seller_gross_margin_pct":margin,
            "eliminated":elim,"calculated_upii_sar":elim,"eliminated_unrealized_profit_sar":elim,
            "subsequent_period_rule":"Auto-reversed to Retained Earnings in P10 once sold externally.",
            "rule":"Auto-reversed to Retained Earnings in P10 once sold externally."}
UPII = [
    _u("UPI-001","RYD_TRADING","JED_LOGISTICS",833333.33,15.0,125000.00),
    _u("UPI-002","KENZ_UAE","KENZ_INDIA",500000.00,20.0,100000.00)]
@app.get("/api/elimination/journals")
def elim_journals():
    return {"vouchers":ELIM_VOUCHERS,"total":len(ELIM_VOUCHERS),"total_eliminated_volume_sar":7869444.10,
            "elimination_entries_posted":len(ELIM_VOUCHERS),"currency":"SAR"}
@app.get("/api/elimination/rules")
def elim_rules():
    return {"rules":ELIM_RULES,"total":len(ELIM_RULES)}
@app.get("/api/elimination/upii")
def elim_upii():
    return {"items":UPII,"total_unrealized_margin":225000.00,"total_unrealized_margin_sar":225000.00}

# -------------------------------------------------------------- ZAKAT ---------
@app.get("/api/zakat/schedule")
def zakat(period: str="P09", year: int=2026):
    return {"reference":"SA-ZATCA-HOLDING-2026","status":"READY_FOR_AUDIT","currency":"SAR",
        "consolidated_zakat_base_sar":109273400.45,
        "estimated_zakat_due_gregorian_sar":2796550.58,
        "estimated_zakat_due_hijri_sar":2731835.01,
        "additions":{
            "total_additions_sar":199520547.32,
            "share_capital_sar":80000000.00,
            "statutory_reserves_sar":15000000.00,
            "retained_earnings_sar":44132999.56,
            "current_year_net_profit_sar":25966808.04,
            "nci_equity_sar":5945217.50,
            "long_term_loans_sar":25000000.00,
            "eosb_provisions_sar":3500000.00},
        "deductions":{
            "total_deductions_sar":90247146.87,
            "net_ppe_sar":79341499.65,
            "goodwill_sar":10905647.22,
            "intercompany_investments_deducted_via_elimination_sar":71250000.00}}
@app.get("/api/zakat/xbrl/export")
def zakat_xbrl(): return {"status":"EXPORT_READY","format":"Qawaem XBRL","note":"replica stub"}

# ----------------------------------------------------------- STATEMENTS -------
@app.get("/api/statements/cashflow")
def cashflow(period: str="P09", year: int=2026, currency: str="SAR"):
    return {"operating":-16366999.91,"investing":-90354524.65,"financing":169195324.56,
        "closing_cash":62539100.00,"tie_out":"RECONCILED","delta":0.00}
@app.get("/api/statements/comprehensive-income")
def oci(period: str="P09", year: int=2026, currency: str="SAR"):
    return {"profit_parent":25966808.04,"profit_nci":900492.50,"total_comprehensive_income":26825222.76,
        "basic_eps":3.2459,"diluted_eps":3.1475}
@app.get("/api/statements/equity")
def equity(period: str="P09", year: int=2026, currency: str="SAR"):
    return {"total_equity":171020547.32,"delta":0.00,"columns":["310000","320000","330000","340000","350000","360000","300000"]}
@app.get("/api/statements/variance")
def variance(period: str="P09", year: int=2026, currency: str="SAR"):
    return {"rows":[{"account":"100000","actual":236873547.32,"budget":233213025.00,"variance":3660522.32,"var_pct":1.6,"polarity":"Favorable"}]}

# ----------------------------------------------------------- WORKFLOWS --------
WF_TEMPLATES = [
    {"id":"WF-MONTHLY-CLOSE","name":"Monthly Statutory Consolidation Close","name_ar":"إقفال التوحيد الشهري","category":"PERIOD_CLOSE","description":"End-to-end 4-stage IFRS 10 / SOCPA statutory consolidation approval workflow.","is_active":True,"require_sod":True,"stages":[
        {"stage_id":"S1","order":1,"name":"Entity Trial Balance Submission","assigned_role":"Subsidiary Accountant","action_type":"SUBMIT","sla_hours":24,"auto_gate":"TB_BALANCED","require_comment":False},
        {"stage_id":"S2","order":2,"name":"FX Translation & ICMR Reconciliation","assigned_role":"Group Financial Controller","action_type":"REVIEW","sla_hours":24,"auto_gate":"ICMR_TOLERANCE","require_comment":True},
        {"stage_id":"S3","order":3,"name":"Eliminations, COI & Statutory Review","assigned_role":"Group Financial Controller","action_type":"APPROVE","sla_hours":48,"auto_gate":"BS_ZERO_EQUILIBRIUM","require_comment":True},
        {"stage_id":"S4","order":4,"name":"Executive Sign-Off & Period Lock","assigned_role":"Super Administrator","action_type":"LOCK","sla_hours":24,"auto_gate":"BS_ZERO_EQUILIBRIUM","require_comment":True}]},
    {"id":"WF-JOURNAL-APPROVAL","name":"Manual Top-Side Journal Approval (SOX 404)","name_ar":"اعتماد القيود اليدوية","category":"JOURNAL_APPROVAL","description":"Strict dual-control Maker-Checker approval pipeline.","is_active":True,"require_sod":True,"stages":[
        {"stage_id":"S1","order":1,"name":"Maker Draft & Balance Verification","assigned_role":"Subsidiary Accountant","action_type":"SUBMIT","sla_hours":12,"auto_gate":"TB_BALANCED","require_comment":False},
        {"stage_id":"S2","order":2,"name":"Controller Independent Review & Post","assigned_role":"Group Financial Controller","action_type":"APPROVE","sla_hours":24,"auto_gate":"NONE","require_comment":True}]},
    {"id":"WF-IC-DISPUTE","name":"Intercompany Variance & Dispute Escalation","name_ar":"تصعيد نزاعات الأرصدة البينية","category":"ICMR_DISPUTE","description":"Resolves bilateral intercompany mismatches exceeding group tolerance.","is_active":True,"require_sod":False,"stages":[
        {"stage_id":"S1","order":1,"name":"Counterparty Evidence Upload","assigned_role":"Subsidiary Accountant","action_type":"SUBMIT","sla_hours":24,"auto_gate":"NONE","require_comment":True},
        {"stage_id":"S2","order":2,"name":"Group Controller Resolution Sign-Off","assigned_role":"Group Financial Controller","action_type":"APPROVE","sla_hours":24,"auto_gate":"ICMR_TOLERANCE","require_comment":True}]}]
@app.get("/api/workflows/templates")
def wf_templates(): return {"status":"SUCCESS","templates":(DB.wf_templates() if DB.enabled else None) or WF_TEMPLATES}
@app.get("/api/workflows/instances")
def wf_instances(): return {"instances":STORE["wf_instances"]}
@app.get("/api/workflows/sla-status")
def wf_sla(): return {"status":"OK","breaches":0,"at_risk":0}

# ----------------------------------------------------------- ADMIN ------------
ROLES = [
    {"role":"Super Administrator","users":1,"permissions":PERMISSIONS},
    {"role":"Group Financial Controller","users":1,"permissions":{**PERMISSIONS,"can_manage_users":False}},
    {"role":"Subsidiary Accountant","users":0,"permissions":{k:(k in ("can_view_reports","can_release_data")) for k in PERMISSIONS}},
    {"role":"External Auditor (Read-Only)","users":0,"permissions":{k:(k=="can_view_reports") for k in PERMISSIONS}}]
USERS = [ADMIN_USER,
    {"id":"USR-002","username":"test admin","full_name":"Test Admin","email":"Test@kenzEPM.kenzaihub.io","department":"Finance","role":"Group Financial Controller","assigned_entities":["ALL_ENTITIES"],"status":"ACTIVE","mfa_enabled":False,"last_login":"2026-11-30 11:24:44"}]
@app.get("/api/admin/users")
def admin_users(): return {"users":(DB.users() if DB.enabled else None) or USERS}
@app.get("/api/admin/roles")
def admin_roles(): return {"roles":(DB.roles() if DB.enabled else None) or ROLES}
@app.get("/api/admin/security-policy")
def sec_policy():
    return {"status":"SUCCESS","policy":{"min_password_length":8,"require_uppercase":True,"require_number":True,
        "require_special_char":True,"max_failed_login_attempts":5,"session_timeout_minutes":480,
        "enforce_sod":True,"allow_api_keys":True,"require_admin_mfa":False}}
@app.get("/api/admin/sessions")
def sessions(): return {"sessions":[
    {"id":"SES-06835A0E","user":"admin","role":"Super Administrator","ip":"103.131.9.88","started":"2026-12-01 03:40:57","expires":"2026-12-01 11:40:57"},
    {"id":"SES-43BBD02F","user":"admin","role":"Super Administrator","ip":"154.57.213.176","started":"2026-12-01 06:14:24","expires":"2026-12-01 14:14:24"}]}
@app.get("/api/admin/audit-logs")
def audit_logs(): return {"events":[
    {"ts":NOW(),"user":"admin","role":"Super Administrator","action":"LOGIN_SUCCESS","module":"Authentication","details":"Replica session started.","status":"SUCCESS"}],"total":1}
@app.get("/api/admin/backups")
def backups():
    base=[{"filename":f"kenz_epm_2026120{d}_020001_daily_cron.duckdb","size_kb":12.0,"sha256":"de2aa537374b"} for d in (1,0)]
    return {"backups":base+STORE["backups"]}
@app.get("/api/admin/tenants")
def tenants(): return {"tenants":[{"id":"TEN-001","name":"Kenz EPM Primary Holding Group","default":True,"currency":"SAR","standard":"IFRS 10 / SOCPA / ZATCA","status":"ACTIVE"}]}
@app.get("/api/admin/sso/config")
def admin_sso(): return {"enabled":False,"provider":"Microsoft Entra ID"}
@app.get("/api/admin/notifications/config")
def notif_cfg(): return {"smtp_active":True,"teams_active":False}
@app.get("/api/admin/notifications/deliveries")
def notif_del(): return {"deliveries":[]}
@app.get("/api/admin/api-connectors")
def api_connectors(): return {"connectors":[
    {"id":"CONN-FUSION","system":"Oracle Fusion Cloud Financials (GL)","protocol":"REST","auth":"OAUTH2","endpoint":"https://fa-espm-saasfaprod1.fa.ocs.oraclecloud.com/fscmRestApi/resources/latest/ledgerBalances","status":"CONFIGURED_STANDBY","last_check":None},
    {"id":"CONN-S4HANA","system":"SAP S/4HANA Cloud (RISE with SAP)","protocol":"ODATA_V4","auth":"OAUTH2","endpoint":"https://my300120.s4hana.ondemand.com/sap/opu/odata4/sap/api_trial_balance_srv","status":"CONFIGURED_STANDBY","last_check":None}]}
@app.get("/api/admin/api-connectors/sync-runs")
def sync_runs(): return {"runs":[]}
@app.get("/api/api-console/keys")
def list_keys(): return {"keys": DB.keys() if DB.enabled else STORE["api_keys"]}
@app.get("/api/api-console/webhooks")
def list_webhooks(): return {"webhooks": DB.webhooks() if DB.enabled else STORE["webhooks"]}
@app.get("/api/journals")
def list_journals(period: str="P09", year: int=2026):
    return {"status":"SUCCESS","journals": DB.journals(year, period) if DB.enabled else STORE["journals"]}
@app.get("/api/model/workbench/overview")
def model_overview(): return {"models":3,"measures":8,"dimensions":6}
@app.get("/api/ai/config")
def ai_config(): return {"active":"deterministic","model":"kenz-deterministic-kernel","firewall":"ENFORCED"}

# =========================================================== MUTATIONS ========
PIPELINE = {"status":"COMPLETED","year":2026,"period":"P09",
    "fx_translation":{"status":"SUCCESS","method_applied":"IAS_21_FLOW_BASED","target_currency":"SAR","total_group_cta_sar":-65300.0,"total_abs_cta_sar":241300.0,"entities_processed":10},
    "ic_matching":{"status":"WARNINGS_PRESENT","pairs_reconciled":2,"disputed_pairs":1,"total_variance_sar":55140.34,"tolerance_limit_sar":5000.0},
    "eliminations":{"status":"SUCCESS","elimination_entries_posted":7,"total_eliminated_volume_sar":7869444.1},
    "consolidation_of_investments":{"status":"SUCCESS","statutory_goodwill":10905647.22,"nci_equity":5945217.5},
    "zakat_base":{"status":"SUCCESS","consolidated_zakat_base":109273400.45,"estimated_zakat_due":2796550.58},
    "validations":{"status":"WARNINGS_PRESENT","passed":5,"total":6}}

@app.post("/api/consolidation/run")
def consolidation_run(year: int=2026, period: str="P09"): return PIPELINE
@app.post("/api/consolidation/carryforward")
def carryforward(year: int=2026, period: str="P09"):
    return {"status":"SUCCESS","source_period":"2026.P09","target_period":"2026.P10","rollover_mode":"MID_YEAR_YTD_CARRYFORWARD","entities_carried_forward":8,"opening_rows_posted":96,"auto_reversals_created":0}
@app.post("/api/fx/sync")
def fx_sync(): return {"status":"SUCCESS","live_http_fetched":True,"timestamp":NOW(),"synced_pairs_count":7,"provider":"open.er-api.com Live Forex Feed + SAMA Fixed Peg Parity","pegged_enforced":["USD/SAR (3.7500)","AED/SAR (1.0210)"]}
@app.post("/api/fx/translate")
def fx_translate(): return PIPELINE["fx_translation"]
@app.post("/api/fx/simulate")
async def fx_simulate(req: Request):
    b=await _json(req); amt=b.get("local_amount",0); rate={"USD":3.75,"AED":1.021,"INR":0.0448}.get(b.get("source_currency","USD"),1.0)
    return {"status":"SUCCESS","source_currency":b.get("source_currency"),"target_currency":"SAR","account_code":b.get("account_code"),"local_amount":amt,"rate_applied":rate,"rate_type":"Closing Spot","translated_amount":round(amt*rate,2),"cta_account":"340000"}
@app.post("/api/model/simulate")
async def model_simulate(req: Request): return {"status":"SIMULATION_SUCCESS","adapter_id":"oracle_fusion","year":2026,"period":"P09","records_processed":5}
@app.post("/api/model/workbench/mappings/validate")
async def map_validate(req: Request): return {"is_valid":True,"syntax_type":"KENZ_SEMANTIC_DSL","expression":"","sample_output":"RESOLVED<>('1000')"}
@app.post("/api/model/workbench/mappings/deploy")
async def map_deploy(req: Request): return {"status":"DEPLOYED","adapter_id":"oracle_fusion","rules_compiled":8,"message":"Compiled 8 mapping rules."}
@app.post("/api/elimination/run")
def elim_run(): return {"status":"SUCCESS","currency":"SAR","elimination_entries_posted":7,"total_eliminated_volume_sar":7869444.1,"vouchers":ELIM_VOUCHERS}
@app.post("/api/elimination/rollback")
def elim_rollback(): return {"status":"ROLLED_BACK","message":"All elimination entries for P09 2026 have been reverted from the cube."}
@app.post("/api/monitor/lock")
async def mon_lock(req: Request):
    b=await _json(req); ec=b.get("entity_code"); locked=b.get("is_locked",True); yr=b.get("year",2026); pd=b.get("period","P09")
    if DB.enabled: DB.set_lock(ec, yr, pd, locked)
    else: STORE["locks"][ec]=locked
    return {"status":"SUCCESS","entity_code":ec,"is_locked":locked}
@app.post("/api/monitor/task/execute")
async def mon_task(req: Request):
    b=await _json(req); ec=b.get("entity_code"); tn=b.get("task_name")
    if not ec or not tn: return JSONResponse({"detail":"entity_code and task_name required"},400)
    locks = DB.locks() if DB.enabled else STORE["locks"]
    if locks.get(ec): return JSONResponse({"detail":f"ENTITY_LOCKED: Entities ['{ec}'] are locked for period 2026.P09. Unlock before mutating."},409)
    return {"status":"SUCCESS","entity_code":ec,"task_name":tn,"task_status":"COMPLETED"}
@app.post("/api/monitor")
def mon_post(): return {"status":"OK"}
@app.post("/api/journals")
async def create_journal(req: Request):
    b=await _json(req); lines=b.get("lines") or []
    if not lines: return JSONResponse({"detail":"Journal must contain at least one line item."},400)
    if round(sum(l.get("debit",0) for l in lines),2)!=round(sum(l.get("credit",0) for l in lines),2):
        return JSONResponse({"detail":"Journal is not balanced (Σdebit ≠ Σcredit)."},400)
    j={"id":str(uuid.uuid4()),"journal_number":"JRN-"+datetime.date.today().strftime("%Y%m%d")+"-"+uuid.uuid4().hex[:6].upper(),
        "period":"P09","year":2026,"entity_code":b.get("entity_code"),"audit_layer":b.get("journal_type","MAN_ADJ_GRP"),
        "currency":"SAR","auto_reverse":b.get("auto_reverse",False),"status":"PENDING_APPROVAL","maker":"USR-001","lines":lines,"description":b.get("description")}
    if DB.enabled: DB.add_journal(j)
    else: STORE["journals"].append(j)
    return {"status":"SUCCESS","journal":j}
@app.post("/api/api-console/keys")
async def issue_key(req: Request):
    b=await _json(req); k={"id":"KEY-"+uuid.uuid4().hex[:6].upper(),"name":b.get("label","Integration Key"),
        "prefix":"kenz_ak_"+uuid.uuid4().hex[:6]+"••••••","scope":b.get("scope","READ_ONLY"),"status":"ACTIVE",
        "rate_limit_rpm":b.get("rate_limit",120),"created_by":"admin","created_at":NOW()}
    if DB.enabled: DB.add_key(k)
    else: STORE["api_keys"].append(k)
    return {"status":"SUCCESS","api_key":k}
@app.delete("/api/api-console/keys/{kid}")
def del_key(kid: str):
    if DB.enabled: DB.del_key(kid)
    else: STORE["api_keys"]=[k for k in STORE["api_keys"] if k["id"]!=kid]
    return {"status":"SUCCESS"}
@app.post("/api/api-console/webhooks")
async def add_webhook(req: Request):
    b=await _json(req); w={"id":"WHK-"+uuid.uuid4().hex[:6].upper(),"name":b.get("name"),"url":b.get("url"),
        "events":b.get("events",[]),"secret":"whs••••••"+uuid.uuid4().hex[:2],"is_active":True,"last_triggered":None,"last_status":"READY"}
    if DB.enabled: DB.add_webhook(w)
    else: STORE["webhooks"].append(w)
    return {"status":"SUCCESS","webhook":w}
@app.delete("/api/api-console/webhooks/{wid}")
def del_webhook(wid: str):
    if DB.enabled: DB.del_webhook(wid)
    else: STORE["webhooks"]=[w for w in STORE["webhooks"] if w["id"]!=wid]
    return {"status":"SUCCESS"}
@app.post("/api/workflows/instances")
async def launch_wf(req: Request):
    b=await _json(req); tid=b.get("template_id"); tpl=next((t for t in WF_TEMPLATES if t["id"]==tid),None)
    inst={"id":"WFI-"+uuid.uuid4().hex[:6].upper(),"template_id":tid,"template_name":tpl["name"] if tpl else tid,
        "category":tpl["category"] if tpl else "","title":(tpl["name"] if tpl else "")+" — 2026.P09","status":"IN_PROGRESS","current_stage":1,"created_at":NOW()}
    STORE["wf_instances"].append(inst); return {"status":"SUCCESS","instance":inst}
@app.post("/api/workflows/sla-escalate")
def sla_escalate(): return {"status":"SUCCESS","escalated":0}
@app.post("/api/admin/backups")
def create_backup():
    bk={"filename":f"kenz_epm_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_manual.duckdb","size_kb":12.0,"label":"manual","created_at_utc":NOW(),"sha256":"de2aa537374b"}
    STORE["backups"].insert(0,bk); return {"status":"SUCCESS","backup":bk}
@app.post("/api/admin/security-policy")
async def save_policy(req: Request): return {"status":"SUCCESS","policy":(await _json(req)).get("policy",{})}
@app.post("/api/setup/fs-items")
async def create_fs(req: Request):
    b=await _json(req); STORE["fs_items_extra"].append(b); return {"status":"SUCCESS","fs_item":b}
@app.delete("/api/setup/fs-items/{code}")
def del_fs(code: str): STORE["fs_items_extra"]=[x for x in STORE["fs_items_extra"] if x.get("code")!=code]; return {"status":"SUCCESS"}
@app.post("/api/setup/workspace/restore-demo")
def restore_demo():
    for key in ("api_keys","webhooks","wf_instances","journals","fs_items_extra","backups"): STORE[key]=[]
    STORE["locks"]={}
    return {"status":"SUCCESS","mode":"DEMO_DATASET","workspace_status":{"mode":"DEMO_DATASET","standalone_ready":True,"erp_connectivity_required":False,"workspace_meta":{"mode":"DEMO_DATASET","group_currency":"SAR","accounting_standard":"IFRS 10 / SOCPA","fiscal_year":2026}}}
@app.get("/api/setup/workspace/status")
def ws_status(): return {"mode":"DEMO_DATASET","standalone_ready":True,"erp_connectivity_required":False}
@app.post("/api/ai/prompt")
async def ai_prompt(req: Request):
    b=await _json(req); p=(b.get("prompt") or "").lower()
    ans="Grounded reply (replica). "
    if "zakat" in p: ans+="Consolidated Zakat Base: 109,273,400.45 SAR; Est. Zakat Due (Gregorian): 2,796,550.58 SAR."
    elif "revenue" in p or "margin" in p: ans+="Consolidated Revenue 123,058,200.29 SAR; Gross Profit 61,473,644.98; Net Margin 21.1%."
    else: ans+="Consolidated Net Income 25,966,808.04 SAR; Total Assets 236,873,547.32; BS Delta 0.00."
    return {"status":"SUCCESS","grounded_facts":8,"answer":ans,"kernel":"Audited Deterministic Kernel"}
@app.post("/api/admin/api-connectors/{cid}/ping")
def ping(cid: str): return {"status":"CONNECTED","latency_ms":370,"message":f"{cid}: CONNECTED (370 ms) — DNS resolved."}
@app.post("/api/icmr/dispute")
async def icmr_dispute(req: Request):
    b=await _json(req)
    if not b.get("doc_id"): return JSONResponse({"detail":"doc_id is required."},400)
    return {"status":"RESOLVED","doc_id":b.get("doc_id")}

# -------------------------------------------------------- helpers / static ----
async def _json(req: Request):
    try: return await req.json()
    except Exception: return {}

# generic fallthrough for any un-implemented GET /api/* → empty-ish 200
@app.get("/api/{path:path}")
def api_fallback(path: str): return {"status":"OK","replica_stub":True,"path":"/api/"+path}
@app.post("/api/{path:path}")
async def api_fallback_post(path: str, req: Request): return {"status":"SUCCESS","replica_stub":True,"path":"/api/"+path}

# ---- static frontend + SPA fallback -----------------------------------------
@app.get("/assets/{fname}")
def assets(fname: str):
    p=os.path.join(FRONTEND,"assets",fname)
    return FileResponse(p) if os.path.exists(p) else Response(status_code=404)
@app.get("/")
@app.get("/{full_path:path}")
def spa(full_path: str=""):
    idx=os.path.join(FRONTEND,"index.html")
    if os.path.exists(idx): return FileResponse(idx)
    return HTMLResponse("<h1>Kenz EPM replica</h1><p>frontend/index.html missing</p>")
