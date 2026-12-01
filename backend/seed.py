"""
Kenz EPM — local replica seed data.
Values captured live (as admin) from kenzepm.kenzaihub.io, period 2026.P09, SAR.
This is the real demo dataset; per-entity grid splits are reconstructed where the
live per-cell values were not individually captured (marked RECON).
"""

ENTITIES = [
    {"id": "ENT-001", "code": "SA_HOLDING", "name_en": "Saudi Global Holding Group", "name_ar": "مجموعة القابضة السعودية العالمية", "currency": "SAR", "country": "SA", "parent_id": None, "consolidation_method": "HOLDING", "ownership_pct": 100.0, "source_erp": "Oracle Fusion Cloud", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-002", "code": "RYD_TRADING", "name_en": "Riyadh Trading LLC", "name_ar": "شركة الرياض للتجارة", "currency": "SAR", "country": "SA", "parent_id": "ENT-001", "consolidation_method": "FULL", "ownership_pct": 100.0, "source_erp": "Oracle EBS R12", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-003", "code": "JED_LOGISTICS", "name_en": "Jeddah Logistics Services", "name_ar": "شركة جدة للخدمات اللوجستية", "currency": "SAR", "country": "SA", "parent_id": "ENT-001", "consolidation_method": "FULL", "ownership_pct": 80.0, "source_erp": "Oracle Fusion Cloud", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-004", "code": "US_GLOBAL", "name_en": "US Commercial Holdings LLC", "name_ar": "شركة الاستثمارات الأمريكية", "currency": "USD", "country": "US", "parent_id": "ENT-001", "consolidation_method": "FULL", "ownership_pct": 100.0, "source_erp": "Oracle Fusion Cloud", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-005", "code": "DXB_TECH", "name_en": "Dubai Digital Solutions FZE", "name_ar": "دبي للحلول الرقمية", "currency": "AED", "country": "AE", "parent_id": "ENT-001", "consolidation_method": "FULL", "ownership_pct": 75.0, "source_erp": "SAP S/4HANA Cloud", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-006", "code": "KENZ_HOLDING", "name_en": "KENZ Holding Parent", "name_ar": "كنز القابضة", "currency": "SAR", "country": "SA", "parent_id": None, "consolidation_method": "HOLDING", "ownership_pct": 100.0, "source_erp": "SAP S/4HANA Cloud", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-007", "code": "KENZ_UAE", "name_en": "KENZ UAE Operations", "name_ar": "كنز الإمارات", "currency": "AED", "country": "AE", "parent_id": "ENT-006", "consolidation_method": "FULL", "ownership_pct": 100.0, "source_erp": "Oracle Fusion Cloud", "is_active": True, "first_consol_period": None, "divestiture_period": None},
    {"id": "ENT-008", "code": "KENZ_INDIA", "name_en": "KENZ India Operations Pvt Ltd", "name_ar": "كنز الهند", "currency": "INR", "country": "IN", "parent_id": "ENT-006", "consolidation_method": "FULL", "ownership_pct": 80.0, "source_erp": "Microsoft Dynamics 365", "is_active": True, "first_consol_period": None, "divestiture_period": None},
]

ENTITY_CODES = [e["code"] for e in ENTITIES]

CURRENCIES = [
    {"code": "SAR", "name": "Saudi Riyal", "symbol": "SAR", "role": "GROUP_PRESENTATION", "is_base": True, "decimals": 2, "peg_to": None, "fixed_peg_rate": None},
    {"code": "USD", "name": "US Dollar", "symbol": "$", "role": "FUNCTIONAL", "is_base": False, "decimals": 2, "peg_to": "SAR", "fixed_peg_rate": 3.75},
    {"code": "AED", "name": "UAE Dirham", "symbol": "AED", "role": "FUNCTIONAL", "is_base": False, "decimals": 2, "peg_to": "SAR", "fixed_peg_rate": 1.021},
    {"code": "INR", "name": "Indian Rupee", "symbol": "₹", "role": "FUNCTIONAL", "is_base": False, "decimals": 2, "peg_to": None, "fixed_peg_rate": None},
    {"code": "EUR", "name": "Euro", "symbol": "€", "role": "FOREIGN", "is_base": False, "decimals": 2, "peg_to": None, "fixed_peg_rate": None},
    {"code": "GBP", "name": "British Pound", "symbol": "£", "role": "FOREIGN", "is_base": False, "decimals": 2, "peg_to": None, "fixed_peg_rate": None},
    {"code": "JPY", "name": "Japanese Yen", "symbol": "¥", "role": "FOREIGN", "is_base": False, "decimals": 0, "peg_to": None, "fixed_peg_rate": None},
    {"code": "EGP", "name": "Egyptian Pound", "symbol": "E£", "role": "FOREIGN", "is_base": False, "decimals": 2, "peg_to": None, "fixed_peg_rate": None},
]

FX_RATES = [
    {"id": "FX-AED", "from_currency": "AED", "to_currency": "SAR", "year": 2026, "period": "P09", "closing_spot": 1.0210, "period_average_ptd": 1.0210, "ytd_average": 1.0210, "historical": 1.0210, "is_pegged": True,  "source": "GCC_CENTRAL_BANK_AGREEMENT", "quotation": "DIRECT", "last_updated": "2026-09-30 16:00:00"},
    {"id": "FX-EUR", "from_currency": "EUR", "to_currency": "SAR", "year": 2026, "period": "P09", "closing_spot": 4.0850, "period_average_ptd": 4.0420, "ytd_average": 4.0210, "historical": 3.9800, "is_pegged": False, "source": "EXTERNAL_FOREX_EXCHANGE_API", "quotation": "DIRECT", "last_updated": "2026-09-30 17:15:22"},
    {"id": "FX-GBP", "from_currency": "GBP", "to_currency": "SAR", "year": 2026, "period": "P09", "closing_spot": 4.8820, "period_average_ptd": 4.8250, "ytd_average": 4.7950, "historical": 4.7500, "is_pegged": False, "source": "EXTERNAL_FOREX_EXCHANGE_API", "quotation": "DIRECT", "last_updated": "2026-09-30 17:15:22"},
    {"id": "FX-INR", "from_currency": "INR", "to_currency": "SAR", "year": 2026, "period": "P09", "closing_spot": 0.0442, "period_average_ptd": 0.0445, "ytd_average": 0.0448, "historical": 0.0450, "is_pegged": False, "source": "EXTERNAL_FOREX_EXCHANGE_API", "quotation": "DIRECT", "last_updated": "2026-09-30 17:15:22"},
    {"id": "FX-JPY", "from_currency": "JPY", "to_currency": "SAR", "year": 2026, "period": "P09", "closing_spot": 0.0252, "period_average_ptd": 0.0249, "ytd_average": 0.0247, "historical": 0.0260, "is_pegged": False, "source": "EXTERNAL_FOREX_EXCHANGE_API", "quotation": "DIRECT", "last_updated": "2026-09-30 17:15:22"},
    {"id": "FX-USD", "from_currency": "USD", "to_currency": "SAR", "year": 2026, "period": "P09", "closing_spot": 3.7500, "period_average_ptd": 3.7500, "ytd_average": 3.7500, "historical": 3.7500, "is_pegged": True,  "source": "SAMA_OFFICIAL_FIXED_PEG", "quotation": "DIRECT", "last_updated": "2026-09-30 16:00:00"},
]

FX_CONFIG = {
    "active_method": "IAS_21_FLOW_BASED",
    "period_methods": {"2026.P09": "IAS_21_FLOW_BASED"},
    "group_presentation_currency": "SAR",
    "cta_balance_sheet_account": "340000",
    "cta_pl_difference_account": "710000",
    "opening_flow_code": "F00",
    "movement_flow_code": "F10",
    "cta_flow_code": "F80",
    "closing_flow_code": "F99",
    "account_rate_rules": [
        {"account_type": "AST", "statement": "BALANCE_SHEET", "rate_type": "CLOSING_SPOT", "rate_label": "Closing Spot (CR)", "time_basis": "POINT_IN_TIME", "time_label": "Period End", "diff_target": "340000"},
        {"account_type": "LEQ", "statement": "BALANCE_SHEET", "rate_type": "CLOSING_SPOT", "rate_label": "Closing Spot (CR)", "time_basis": "POINT_IN_TIME", "time_label": "Period End", "diff_target": "340000"},
        {"account_type": "EQT", "statement": "BALANCE_SHEET", "rate_type": "HISTORICAL", "rate_label": "Historical", "time_basis": "HISTORICAL", "time_label": "Acquisition", "diff_target": "340000"},
        {"account_type": "INC", "statement": "INCOME_STATEMENT", "rate_type": "PERIOD_AVERAGE", "rate_label": "Average (AR)", "time_basis": "PERIOD", "time_label": "PTD Avg", "diff_target": "710000"},
        {"account_type": "EXP", "statement": "INCOME_STATEMENT", "rate_type": "PERIOD_AVERAGE", "rate_label": "Average (AR)", "time_basis": "PERIOD", "time_label": "PTD Avg", "diff_target": "710000"},
        {"account_type": "CTA", "statement": "BALANCE_SHEET", "rate_type": "RESIDUAL", "rate_label": "Residual Plug", "time_basis": "RESIDUAL", "time_label": "Balancing", "diff_target": "340000"},
    ],
    "auto_sync_interval_hours": 1,
    "last_sync_timestamp": "2026-09-30 17:15:22",
    "last_sync_status": "SUCCESS",
}

PERIODS = [
    {"period_code": f"2026.P{n:02d}", "period_name": nm, "quarter": q, "start_date": sd, "end_date": ed, "posting_cutoff": pc, "status": st}
    for n, nm, q, sd, ed, pc, st in [
        (1, "January 2026", "Q1", "2026-01-01", "2026-01-31", "2026-02-05", "CLOSED"),
        (2, "February 2026", "Q1", "2026-02-01", "2026-02-28", "2026-03-05", "CLOSED"),
        (3, "March 2026 (Q1 Close)", "Q1", "2026-03-01", "2026-03-31", "2026-04-05", "CLOSED"),
        (4, "April 2026", "Q2", "2026-04-01", "2026-04-30", "2026-05-05", "CLOSED"),
        (5, "May 2026", "Q2", "2026-05-01", "2026-05-31", "2026-06-05", "CLOSED"),
        (6, "June 2026 (Q2 Close)", "Q2", "2026-06-01", "2026-06-30", "2026-07-05", "CLOSED"),
        (7, "July 2026", "Q3", "2026-07-01", "2026-07-31", "2026-08-05", "CLOSED"),
        (8, "August 2026", "Q3", "2026-08-01", "2026-08-31", "2026-09-05", "CLOSED"),
        (9, "September 2026 (Q3 Close)", "Q3", "2026-09-01", "2026-09-30", "2026-10-05", "OPEN"),
        (10, "October 2026", "Q4", "2026-10-01", "2026-10-31", "2026-11-05", "OPEN"),
        (11, "November 2026", "Q4", "2026-11-01", "2026-11-30", "2026-12-05", "FROZEN"),
        (12, "December 2026 (Q4/FY Close)", "Q4", "2026-12-01", "2026-12-31", "2027-01-10", "FROZEN"),
        (13, "P13 Statutory Adjustments", "Q4", "2026-12-31", "2026-12-31", "2027-01-31", "FROZEN"),
    ]
]

FLOWS = [
    {"flow_code": "F00", "name_en": "Opening Balance (Brought Forward)", "name_ar": "رصيد أول المدة المرحل", "rollforward_origin": "F99_PRIOR_YEAR", "statement_impact": "ROLLOVER", "cashflow_category": "NONE_BALANCE_FORWARD", "fx_rate": "OPENING_SPOT"},
    {"flow_code": "F10", "name_en": "Operational Additions / Capex Acquisitions", "name_ar": "إضافات واستحواذات الفترة الرأسمالية", "rollforward_origin": "MANUAL_OR_INGESTED", "statement_impact": "INCREASE", "cashflow_category": "INVESTING_ACTIVITIES", "fx_rate": "PERIOD_AVERAGE"},
    {"flow_code": "F20", "name_en": "Disposals / Write-offs / Amortizations", "name_ar": "استبعادات وإطفاءات الفترة", "rollforward_origin": "MANUAL_OR_INGESTED", "statement_impact": "DECREASE", "cashflow_category": "INVESTING_ACTIVITIES", "fx_rate": "PERIOD_AVERAGE"},
    {"flow_code": "F30", "name_en": "Transfers & Reclassifications", "name_ar": "تحويلات وإعادة تصنيف", "rollforward_origin": "MANUAL_OR_INGESTED", "statement_impact": "NEUTRAL", "cashflow_category": "NONE", "fx_rate": "PERIOD_AVERAGE"},
    {"flow_code": "F80", "name_en": "IAS 21 FX Translation / CTA", "name_ar": "ترجمة العملات الأجنبية", "rollforward_origin": "SYSTEM_FX", "statement_impact": "CTA", "cashflow_category": "FX_EFFECT", "fx_rate": "RESIDUAL"},
    {"flow_code": "F90", "name_en": "Consolidation Eliminations", "name_ar": "استبعادات التوحيد", "rollforward_origin": "SYSTEM_ELIM", "statement_impact": "ELIMINATION", "cashflow_category": "NONE", "fx_rate": "PERIOD_AVERAGE"},
    {"flow_code": "F99", "name_en": "Closing Balance (Carried Forward)", "name_ar": "رصيد آخر المدة", "rollforward_origin": "COMPUTED", "statement_impact": "CLOSING", "cashflow_category": "NONE", "fx_rate": "CLOSING_SPOT"},
]

VERSIONS = [
    {"code": "ACTUAL", "name": "Actual Statutory Close", "category": "Actual", "fx_rate_link": "LIVE_MARKET", "cutoff_period": "2026.P09"},
    {"code": "BUDGET_2026", "name": "Annual Board Approved Budget 2026", "category": "Budget", "fx_rate_link": "BUDGET_PLAN_RATE", "cutoff_period": "2026.P12"},
    {"code": "FORECAST_Q4", "name": "Rolling Corporate Forecast Q4", "category": "Forecast", "fx_rate_link": "Q3_AVG_RATE", "cutoff_period": "2026.P12"},
    {"code": "SIM_STRESS_TEST", "name": "M&A Divestiture What-If Simulation", "category": "Simulation", "fx_rate_link": "STRESS_USD_PEG_BROKEN", "cutoff_period": "2026.P09"},
]

GROUPS = [
    {"code": "CG_GLOBAL_GROUP", "name": "Global Statutory Holding Group", "currency": "SAR", "standard": "IFRS 10 & SOCPA", "controller": "Tariq Al-Mansoor (Group Controller)", "status": "ACTIVE_PRODUCTION",
     "entities": [{"code": "SA_HOLDING", "pct": 100}, {"code": "RYD_TRADING", "pct": 100}, {"code": "JED_LOGISTICS", "pct": 80}, {"code": "US_GLOBAL", "pct": 100}, {"code": "DXB_TECH", "pct": 75}]},
    {"code": "CG_KENZ_IFRS", "name": "KENZ IFRS Benchmark Group", "currency": "SAR", "standard": "IFRS 10 / IAS 21", "controller": "Sarah Al-Ghamdi (Group Consolidation Lead)", "status": "ACTIVE_PRODUCTION",
     "entities": [{"code": "KENZ_HOLDING", "pct": 100}, {"code": "KENZ_UAE", "pct": 100}, {"code": "KENZ_INDIA", "pct": 80}]},
    {"code": "CG_MENA_CORE", "name": "MENA Regional Sub-Consolidation Group", "currency": "SAR", "standard": "IFRS / GCC Unified", "controller": "Fahad Al-Otaibi (Regional Controller)", "status": "ACTIVE_PRODUCTION",
     "entities": [{"code": "SA_HOLDING", "pct": 100}, {"code": "RYD_TRADING", "pct": 100}, {"code": "JED_LOGISTICS", "pct": 80}, {"code": "DXB_TECH", "pct": 75}]},
]
