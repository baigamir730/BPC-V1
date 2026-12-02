"""
Referential-integrity validator for the Kenz EPM replica.
Checks that every cross-reference (link) between data objects resolves to a real
object. Reports dangling links so they can be fixed before seeding Supabase
(whose FK constraints would otherwise reject the seed).
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from backend import seed
from backend.seed_grid import grid as build_grid
from backend import app as A

problems = []
def check(ok, msg):
    if not ok: problems.append(msg)

# ---- build valid-code sets --------------------------------------------------
entity_codes   = {e["code"] for e in seed.ENTITIES}
entity_ids     = {e["id"] for e in seed.ENTITIES}
currency_codes = {c["code"] for c in seed.CURRENCIES}
period_codes   = {p["period_code"] for p in seed.PERIODS}
flow_codes     = {f["flow_code"] for f in seed.FLOWS}
version_codes  = {v["code"] for v in seed.VERSIONS}
group_codes    = {g["code"] for g in seed.GROUPS}
grid_rows      = build_grid()
account_codes  = {r["account_code"] for r in grid_rows}
rule_ids       = {r["rule_id"] for r in A.ELIM_RULES}
role_names     = {r["role"] for r in A.ROLES}
wf_ids         = {t["id"] for t in A.WF_TEMPLATES}

print(f"objects: {len(entity_codes)} entities, {len(account_codes)} accounts, "
      f"{len(currency_codes)} currencies, {len(flow_codes)} flows, {len(period_codes)} periods, "
      f"{len(group_codes)} groups, {len(rule_ids)} elim-rules")

# ---- 1. entity links --------------------------------------------------------
for e in seed.ENTITIES:
    check(e["currency"] in currency_codes, f"entity {e['code']}: currency '{e['currency']}' not in currency master")
    if e["parent_id"] is not None:
        check(e["parent_id"] in entity_ids, f"entity {e['code']}: parent_id '{e['parent_id']}' not an entity")

# ---- 2. consolidation group members -> entities -----------------------------
for g in seed.GROUPS:
    for m in g["entities"]:
        check(m["code"] in entity_codes, f"group {g['code']}: member '{m['code']}' not an entity")

# ---- 3. account (COA) hierarchy + elim targets ------------------------------
with_parent = 0; with_elim = 0
for r in grid_rows:
    pc = r.get("parent_code")
    check(pc is None or pc in account_codes, f"account {r['account_code']}: parent_code '{pc}' not an account")
    if pc: with_parent += 1
    et = r.get("elim_target")
    check(et is None or et in account_codes, f"account {r['account_code']}: elim_target '{et}' not an account")
    if et: with_elim += 1
print(f"  COA hierarchy: {with_parent}/{len(grid_rows)} accounts linked to a parent; "
      f"{with_elim} accounts have an elimination target")

# ---- 4. fx rates -> currencies ----------------------------------------------
for fx in seed.FX_RATES:
    check(fx["from_currency"] in currency_codes, f"fx {fx['id']}: from_currency '{fx['from_currency']}' missing")
    check(fx["to_currency"]   in currency_codes, f"fx {fx['id']}: to_currency '{fx['to_currency']}' missing")

# ---- 5. elimination rules -> accounts ---------------------------------------
for r in A.ELIM_RULES:
    for key in ("dr", "cr", "clearing"):
        v = r.get(key)
        check(v is None or v in account_codes, f"elim_rule {r['rule_id']}: {key} account '{v}' not in COA")

# ---- 6. elimination vouchers -> rules + accounts + entities ------------------
for v in A.ELIM_VOUCHERS:
    check(v["rule_id"] in rule_ids, f"voucher {v['voucher_id']}: rule_id '{v['rule_id']}' not a rule")
    check(v["seller_entity"] in entity_codes, f"voucher {v['voucher_id']}: seller '{v['seller_entity']}' not an entity")
    check(v["buyer_entity"] in entity_codes, f"voucher {v['voucher_id']}: buyer '{v['buyer_entity']}' not an entity")
    check(v["debit_account"] in account_codes, f"voucher {v['voucher_id']}: debit_account '{v['debit_account']}' not in COA")
    check(v["credit_account"] in account_codes, f"voucher {v['voucher_id']}: credit_account '{v['credit_account']}' not in COA")

# ---- 7. ICMR matches -> entities + accounts ---------------------------------
for m in A.ICMR_MATCHES:
    check(m["seller_entity"] in entity_codes, f"icmr: seller '{m['seller_entity']}' not an entity")
    check(m["buyer_entity"] in entity_codes, f"icmr: buyer '{m['buyer_entity']}' not an entity")
    check(m["seller_account"] in account_codes, f"icmr: seller_account '{m['seller_account']}' not in COA")
    check(m["buyer_account"] in account_codes, f"icmr: buyer_account '{m['buyer_account']}' not in COA")

# ---- 8. UPII -> entities ----------------------------------------------------
for u in A.UPII:
    check(u["buyer"] in entity_codes, f"upii {u['upi_code']}: buyer '{u['buyer']}' not an entity")
    check(u["seller"] in entity_codes, f"upii {u['upi_code']}: seller '{u['seller']}' not an entity")

# ---- 9. workflow stages -> templates ----------------------------------------
for t in A.WF_TEMPLATES:
    for s in t["stages"]:
        check("assigned_role" in s, f"wf {t['id']} stage {s.get('stage_id')}: no assigned_role")

# ---- 10. users -> roles -----------------------------------------------------
for usr in A.USERS:
    check(usr["role"] in role_names, f"user {usr['username']}: role '{usr['role']}' not a defined role")

# ---- report -----------------------------------------------------------------
print("\n" + "="*60)
if problems:
    print(f"FOUND {len(problems)} BROKEN/MISSING LINKS:")
    for p in problems: print("  ✗", p)
    sys.exit(1)
else:
    print("ALL LINKS VALID — every object reference resolves.")
