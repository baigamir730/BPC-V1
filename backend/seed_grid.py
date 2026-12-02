"""
Kenz EPM replica — 49-account consolidated grid (2026.P09, SAR).
Columns captured live: local_amount, fx_amount (IAS21 impact), eliminations, consolidated_amount.
Per-entity split (`entities`) is RECON (proportional) — live per-cell values were not
individually captured; drop-in exact values once the full /api/grid is harvested.
"""
# code, name_en, name_ar, type, statement, order, local, fx, elim, consolidated
_ROWS = [
    ("100000","Total Assets","إجمالي الأصول","AST","BS",10,303742899.76,0,-66869352.44,236873547.32),
    ("110000","Current Assets","الأصول المتداولة","AST","BS",20,153151400.11,0,-6524999.66,146626400.45),
    ("111000","Cash and Cash Equivalents","النقد وما في حكمه","AST","BS",30,62539100.00,0,0,62539100.00),
    ("112000","Accounts Receivable - Third Party","العملاء والذمم المدينة التجارية","AST","BS",40,58012300.00,0,0,58012300.00),
    ("112900","Allowance for Expected Credit Losses (IFRS 9)","مخصص الخسائر الائتمانية المتوقعة","AST","BS",50,0,0,0,0),
    ("113000","Intercompany Receivables","ذمم مدينة - شركات شقيقة","AST","BS",60,6350000.00,0,-6299999.66,50000.34),
    ("114000","Inventory","المخزون السلعي","AST","BS",70,26250000.11,0,-225000.00,26025000.11),
    ("120000","Non-Current Assets","الأصول غير المتداولة","AST","BS",80,150591499.65,0,-60344352.78,90247146.87),
    ("121000","Property, Plant & Equipment","الممتلكات والآلات والمعدات","AST","BS",90,79341499.65,0,0,79341499.65),
    ("122000","Investments in Subsidiaries","الاستثمار في الشركات التابعة","AST","BS",100,71250000.00,0,-71250000.00,0),
    ("123000","Goodwill","شهرة التوحيد المالي","AST","BS",110,0,0,10905647.22,10905647.22),
    ("124000","Deferred Tax Asset (IAS 12 UPII)","أصل ضريبي مؤجل","AST","BS",120,0,0,0,0),
    ("125000","Right-of-Use Assets (IFRS 16)","أصول حق الاستخدام","AST","BS",130,0,0,0,0),
    ("200000","Total Liabilities","إجمالي الخصوم","LEQ","BS",140,-72150429.66,0,6297429.66,-65853000.00),
    ("210000","Current Liabilities","الخصوم المتداولة","LEQ","BS",150,-43650429.66,0,6297429.66,-37353000.00),
    ("211000","Accounts Payable - Third Party","الموردون والذمم الدائنة التجارية","LEQ","BS",160,-37353000.00,0,0,-37353000.00),
    ("212000","Intercompany Payables","ذمم دائنة - شركات شقيقة","LEQ","BS",170,-6297429.66,0,6297429.66,0),
    ("213000","Accrued Expenses & Other Current","مصروفات مستحقة وأخرى","LEQ","BS",180,0,0,0,0),
    ("220000","Non-Current Liabilities","الخصوم غير المتداولة","LEQ","BS",190,-28500000.00,0,0,-28500000.00),
    ("221000","Long-Term Bank Loans","قروض بنكية طويلة الأجل","LEQ","BS",200,-25000000.00,0,0,-25000000.00),
    ("222000","Employees End of Service Benefits","مخصص مكافأة نهاية الخدمة","LEQ","BS",210,-3500000.00,0,0,-3500000.00),
    ("223000","Deferred Tax Liability (IAS 12 PPA)","التزام ضريبي مؤجل","LEQ","BS",220,0,0,0,0),
    ("224000","Lease Liabilities - Non-Current","التزامات عقود الإيجار","LEQ","BS",230,0,0,0,0),
    ("300000","Total Equity","إجمالي حقوق الملكية","EQT","BS",240,-231527170.10,-65300.00,60571922.78,-171020547.32),
    ("310000","Share Capital","رأس المال المدفوع","EQT","BS",250,-142665499.56,0,62665499.56,-80000000.00),
    ("320000","Statutory Reserves","الاحتياطي النظامي","EQT","BS",260,-15000000.00,0,0,-15000000.00),
    ("330000","Retained Earnings - Prior Years","الأرباح المبقاة","EQT","BS",270,-46766800.00,0,2633800.44,-44132999.56),
    ("340000","Foreign Currency Translation Reserve (CTA)","احتياطي ترجمة العملات الأجنبية","EQT","BS",280,0,-65300.00,89777.78,24477.78),
    ("345000","Actuarial Remeasurement Reserve (IAS 19 OCI)","احتياطي إعادة القياس الاكتواري","EQT","BS",290,0,0,0,0),
    ("350000","Current Year Net Income (BS Link)","صافي ربح العام الحالي","EQT","BS",300,-27094870.54,0,1128062.50,-25966808.04),
    ("360000","Non-Controlling Interests (NCI)","حقوق الملكية غير المسيطرة","EQT","BS",310,0,0,-5945217.50,-5945217.50),
    ("400000","Revenue","الإيرادات","INC","PL",320,-124402644.73,0,1344444.44,-123058200.29),
    ("410000","Commercial Revenue - Third Party","إيرادات تجارية - أطراف خارجية","INC","PL",330,-123058200.29,0,0,-123058200.29),
    ("420000","Intercompany Revenue","إيرادات بين شركات المجموعة","INC","PL",340,-1344444.44,0,1344444.44,0),
    ("500000","Cost of Goods Sold (COGS)","تكلفة المبيعات","EXP","PL",350,62701429.75,0,-1116874.44,61584555.31),
    ("510000","Third-Party Cost of Sales","تكلفة المبيعات - أطراف خارجية","EXP","PL",360,61359555.31,0,225000.00,61584555.31),
    ("520000","Intercompany Cost of Sales","تكلفة مبيعات - شركات شقيقة","EXP","PL",370,1341874.44,0,-1341874.44,0),
    ("600000","Operating Expenses (OPEX)","المصاريف التشغيلية","EXP","PL",380,34606344.44,0,0,34606344.44),
    ("610000","General & Administrative Expenses","المصاريف العمومية والإدارية","EXP","PL",390,34606344.44,0,0,34606344.44),
    ("620000","Selling & Distribution Expenses","مصاريف البيع والتوزيع","EXP","PL",400,0,0,0,0),
    ("630000","Goodwill Impairment Loss (IAS 36)","خسارة اضمحلال الشهرة","EXP","PL",410,0,0,0,0),
    ("700000","Zakat and Income Tax Expense","مخصص الزكاة وضريبة الدخل","EXP","PL",420,0,0,0,0),
    ("705000","Deferred Tax Benefit / (Expense) - IAS 12","منفعة/مصروف ضريبي مؤجل","EXP","PL",430,0,0,0,0),
    ("710000","Intercompany & Clearing Account","حساب المقاصة بين الشركات","EXP","PL",440,0,0,0,0),
    ("720000","Intercompany Dividend Income","إيرادات توزيعات أرباح بينية","INC","PL",450,0,0,0,0),
    ("730000","Share of Profit / (Loss) of Associates (IAS 28)","حصة في أرباح الشركات الزميلة","INC","PL",460,0,0,0,0),
    ("740000","Bargain Purchase & Remeasurement Gain (IFRS 3)","أرباح الشراء بأقل من القيمة العادلة","INC","PL",470,0,0,0,0),
    ("800000","Net Income Attributable to Group","صافي الدخل العائد للمجموعة","INC","PL",480,-27094870.54,0,1128062.50,-25966808.04),
    ("810000","Net Income Attributable to NCI","صافي الدخل العائد للحقوق غير المسيطرة","INC","PL",490,0,0,900492.50,900492.50),
]

# RECON per-entity weights (sum≈1) used to split local_amount for the consolidating view.
_W = {"SA_HOLDING":0.34,"RYD_TRADING":0.14,"JED_LOGISTICS":0.10,"US_GLOBAL":0.12,
      "DXB_TECH":0.08,"KENZ_HOLDING":0.12,"KENZ_UAE":0.06,"KENZ_INDIA":0.04}

def _entities(local):
    return {c: round(local * w, 2) for c, w in _W.items()}

_CODES = {r[0] for r in _ROWS}
# Elimination-target links (IC accounts that net against each other / COI)
_ELIM_TARGET = {"113000":"212000","212000":"113000","122000":"310000",
                "420000":"520000","520000":"420000","720000":"330000"}

def _parent(code):
    """Resolve the COA rollup parent for a 6-digit account code."""
    if code[1:] == "00000":            # top-level control (100000, 200000, …)
        p = None
    elif code[2:] == "0000":           # sub-total (110000 → 100000)
        p = code[0] + "00000"
    else:                               # leaf (111000 → 110000, 112900 → 110000)
        p = code[:2] + "0000"
    return p if (p in _CODES) else None

def grid(currency="SAR", fx_rate=1.0):
    rows = []
    for code,en,ar,typ,stmt,order,local,fx,elim,cons in _ROWS:
        rows.append({
            "account_code": code, "name_en": en, "name_ar": ar, "type": typ,
            "statement": "BALANCE_SHEET" if stmt=="BS" else "INCOME_STATEMENT",
            "parent_code": _parent(code), "elim_target": _ELIM_TARGET.get(code), "order_seq": order,
            "local_amount": round(local/fx_rate,2), "fx_amount": round(fx/fx_rate,2),
            "elim_amount": round(elim/fx_rate,2), "eliminations": round(elim/fx_rate,2),
            "consolidated_amount": round(cons/fx_rate,2),
            "entities": {k: round(v/fx_rate,2) for k,v in _entities(local).items()},
            "presentation_currency": currency, "presentation_fx_rate": fx_rate,
            "currency_decimals": 2, "reporting_standard": "IFRS 10 / SOCPA",
        })
    return rows
