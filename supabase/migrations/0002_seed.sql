-- Kenz EPM seed data (generated). Run AFTER 0001_schema.sql.
set search_path = kenz, public;

insert into app_role (name, permissions, is_system, user_count) values
  ('Super Administrator', '{"can_view_reports": true, "can_release_data": true, "can_run_fx": true, "can_resolve_ic_disputes": true, "can_post_eliminations": true, "can_run_coi": true, "can_approve_journals": true, "can_lock_period": true, "can_export_zatca_xbrl": true, "can_modify_models": true, "can_manage_workflows": true, "can_manage_erp_integrations": true, "can_manage_api_keys": true, "can_manage_users": true}'::jsonb, true, 1),
  ('Group Financial Controller', '{"can_view_reports": true, "can_release_data": true, "can_run_fx": true, "can_resolve_ic_disputes": true, "can_post_eliminations": true, "can_run_coi": true, "can_approve_journals": true, "can_lock_period": true, "can_export_zatca_xbrl": true, "can_modify_models": true, "can_manage_workflows": true, "can_manage_erp_integrations": true, "can_manage_api_keys": true, "can_manage_users": false}'::jsonb, false, 1),
  ('Subsidiary Accountant', '{"can_view_reports": true, "can_release_data": true, "can_run_fx": false, "can_resolve_ic_disputes": false, "can_post_eliminations": false, "can_run_coi": false, "can_approve_journals": false, "can_lock_period": false, "can_export_zatca_xbrl": false, "can_modify_models": false, "can_manage_workflows": false, "can_manage_erp_integrations": false, "can_manage_api_keys": false, "can_manage_users": false}'::jsonb, false, 0),
  ('External Auditor (Read-Only)', '{"can_view_reports": true, "can_release_data": false, "can_run_fx": false, "can_resolve_ic_disputes": false, "can_post_eliminations": false, "can_run_coi": false, "can_approve_journals": false, "can_lock_period": false, "can_export_zatca_xbrl": false, "can_modify_models": false, "can_manage_workflows": false, "can_manage_erp_integrations": false, "can_manage_api_keys": false, "can_manage_users": false}'::jsonb, false, 0)
on conflict (name) do nothing;

insert into app_user (id, username, full_name, email, department, role, assigned_entities, status, mfa_enabled, last_login) values
  ('USR-001', 'admin', 'System Administrator', 'admin@kenzepm.local', 'Group Administration', 'Super Administrator', '["ALL_ENTITIES"]'::jsonb, 'ACTIVE', false, '2026-12-02T03:56:15.932340'),
  ('USR-002', 'test admin', 'Test Admin', 'Test@kenzEPM.kenzaihub.io', 'Finance', 'Group Financial Controller', '["ALL_ENTITIES"]'::jsonb, 'ACTIVE', false, '2026-11-30 11:24:44')
on conflict (id) do nothing;

insert into security_policy (id) values (1) on conflict (id) do nothing;

insert into currency (code, name, symbol, role, is_base, decimals, peg_to, fixed_peg_rate) values
  ('SAR', 'Saudi Riyal', 'SAR', 'GROUP_PRESENTATION', true, 2, NULL, NULL),
  ('USD', 'US Dollar', '$', 'FUNCTIONAL', false, 2, 'SAR', 3.75),
  ('AED', 'UAE Dirham', 'AED', 'FUNCTIONAL', false, 2, 'SAR', 1.021),
  ('INR', 'Indian Rupee', '₹', 'FUNCTIONAL', false, 2, NULL, NULL),
  ('EUR', 'Euro', '€', 'FOREIGN', false, 2, NULL, NULL),
  ('GBP', 'British Pound', '£', 'FOREIGN', false, 2, NULL, NULL),
  ('JPY', 'Japanese Yen', '¥', 'FOREIGN', false, 0, NULL, NULL),
  ('EGP', 'Egyptian Pound', 'E£', 'FOREIGN', false, 2, NULL, NULL)
on conflict (code) do nothing;

insert into entity (id, code, name_en, name_ar, currency, country, parent_code, consolidation_method, ownership_pct, source_erp, is_active, first_consol_period, divestiture_period) values
  ('ENT-001', 'SA_HOLDING', 'Saudi Global Holding Group', 'مجموعة القابضة السعودية العالمية', 'SAR', 'SA', NULL, 'HOLDING', 100.0, 'Oracle Fusion Cloud', true, NULL, NULL),
  ('ENT-002', 'RYD_TRADING', 'Riyadh Trading LLC', 'شركة الرياض للتجارة', 'SAR', 'SA', NULL, 'FULL', 100.0, 'Oracle EBS R12', true, NULL, NULL),
  ('ENT-003', 'JED_LOGISTICS', 'Jeddah Logistics Services', 'شركة جدة للخدمات اللوجستية', 'SAR', 'SA', NULL, 'FULL', 80.0, 'Oracle Fusion Cloud', true, NULL, NULL),
  ('ENT-004', 'US_GLOBAL', 'US Commercial Holdings LLC', 'شركة الاستثمارات الأمريكية', 'USD', 'US', NULL, 'FULL', 100.0, 'Oracle Fusion Cloud', true, NULL, NULL),
  ('ENT-005', 'DXB_TECH', 'Dubai Digital Solutions FZE', 'دبي للحلول الرقمية', 'AED', 'AE', NULL, 'FULL', 75.0, 'SAP S/4HANA Cloud', true, NULL, NULL),
  ('ENT-006', 'KENZ_HOLDING', 'KENZ Holding Parent', 'كنز القابضة', 'SAR', 'SA', NULL, 'HOLDING', 100.0, 'SAP S/4HANA Cloud', true, NULL, NULL),
  ('ENT-007', 'KENZ_UAE', 'KENZ UAE Operations', 'كنز الإمارات', 'AED', 'AE', NULL, 'FULL', 100.0, 'Oracle Fusion Cloud', true, NULL, NULL),
  ('ENT-008', 'KENZ_INDIA', 'KENZ India Operations Pvt Ltd', 'كنز الهند', 'INR', 'IN', NULL, 'FULL', 80.0, 'Microsoft Dynamics 365', true, NULL, NULL)
on conflict (id) do nothing;

update entity set parent_code = 'SA_HOLDING' where code = 'RYD_TRADING';
update entity set parent_code = 'SA_HOLDING' where code = 'JED_LOGISTICS';
update entity set parent_code = 'SA_HOLDING' where code = 'US_GLOBAL';
update entity set parent_code = 'SA_HOLDING' where code = 'DXB_TECH';
update entity set parent_code = 'KENZ_HOLDING' where code = 'KENZ_UAE';
update entity set parent_code = 'KENZ_HOLDING' where code = 'KENZ_INDIA';

insert into consol_group (code, name, currency, standard, controller, status) values
  ('CG_GLOBAL_GROUP', 'Global Statutory Holding Group', 'SAR', 'IFRS 10 & SOCPA', 'Tariq Al-Mansoor (Group Controller)', 'ACTIVE_PRODUCTION'),
  ('CG_KENZ_IFRS', 'KENZ IFRS Benchmark Group', 'SAR', 'IFRS 10 / IAS 21', 'Sarah Al-Ghamdi (Group Consolidation Lead)', 'ACTIVE_PRODUCTION'),
  ('CG_MENA_CORE', 'MENA Regional Sub-Consolidation Group', 'SAR', 'IFRS / GCC Unified', 'Fahad Al-Otaibi (Regional Controller)', 'ACTIVE_PRODUCTION')
on conflict (code) do nothing;

insert into group_member (group_code, entity_code, ownership_pct) values
  ('CG_GLOBAL_GROUP', 'SA_HOLDING', 100),
  ('CG_GLOBAL_GROUP', 'RYD_TRADING', 100),
  ('CG_GLOBAL_GROUP', 'JED_LOGISTICS', 80),
  ('CG_GLOBAL_GROUP', 'US_GLOBAL', 100),
  ('CG_GLOBAL_GROUP', 'DXB_TECH', 75),
  ('CG_KENZ_IFRS', 'KENZ_HOLDING', 100),
  ('CG_KENZ_IFRS', 'KENZ_UAE', 100),
  ('CG_KENZ_IFRS', 'KENZ_INDIA', 80),
  ('CG_MENA_CORE', 'SA_HOLDING', 100),
  ('CG_MENA_CORE', 'RYD_TRADING', 100),
  ('CG_MENA_CORE', 'JED_LOGISTICS', 80),
  ('CG_MENA_CORE', 'DXB_TECH', 75)
on conflict (group_code,entity_code) do nothing;

insert into fiscal_period (period_code, period_name, quarter, start_date, end_date, posting_cutoff, status) values
  ('2026.P01', 'January 2026', 'Q1', '2026-01-01', '2026-01-31', '2026-02-05', 'CLOSED'),
  ('2026.P02', 'February 2026', 'Q1', '2026-02-01', '2026-02-28', '2026-03-05', 'CLOSED'),
  ('2026.P03', 'March 2026 (Q1 Close)', 'Q1', '2026-03-01', '2026-03-31', '2026-04-05', 'CLOSED'),
  ('2026.P04', 'April 2026', 'Q2', '2026-04-01', '2026-04-30', '2026-05-05', 'CLOSED'),
  ('2026.P05', 'May 2026', 'Q2', '2026-05-01', '2026-05-31', '2026-06-05', 'CLOSED'),
  ('2026.P06', 'June 2026 (Q2 Close)', 'Q2', '2026-06-01', '2026-06-30', '2026-07-05', 'CLOSED'),
  ('2026.P07', 'July 2026', 'Q3', '2026-07-01', '2026-07-31', '2026-08-05', 'CLOSED'),
  ('2026.P08', 'August 2026', 'Q3', '2026-08-01', '2026-08-31', '2026-09-05', 'CLOSED'),
  ('2026.P09', 'September 2026 (Q3 Close)', 'Q3', '2026-09-01', '2026-09-30', '2026-10-05', 'OPEN'),
  ('2026.P10', 'October 2026', 'Q4', '2026-10-01', '2026-10-31', '2026-11-05', 'OPEN'),
  ('2026.P11', 'November 2026', 'Q4', '2026-11-01', '2026-11-30', '2026-12-05', 'FROZEN'),
  ('2026.P12', 'December 2026 (Q4/FY Close)', 'Q4', '2026-12-01', '2026-12-31', '2027-01-10', 'FROZEN'),
  ('2026.P13', 'P13 Statutory Adjustments', 'Q4', '2026-12-31', '2026-12-31', '2027-01-31', 'FROZEN')
on conflict (period_code) do nothing;

insert into version_scenario (code, name, category, fx_rate_link, cutoff_period) values
  ('ACTUAL', 'Actual Statutory Close', 'Actual', 'LIVE_MARKET', '2026.P09'),
  ('BUDGET_2026', 'Annual Board Approved Budget 2026', 'Budget', 'BUDGET_PLAN_RATE', '2026.P12'),
  ('FORECAST_Q4', 'Rolling Corporate Forecast Q4', 'Forecast', 'Q3_AVG_RATE', '2026.P12'),
  ('SIM_STRESS_TEST', 'M&A Divestiture What-If Simulation', 'Simulation', 'STRESS_USD_PEG_BROKEN', '2026.P09')
on conflict (code) do nothing;

insert into movement_flow (flow_code, name_en, name_ar, rollforward_origin, statement_impact, cashflow_category, fx_rate) values
  ('F00', 'Opening Balance (Brought Forward)', 'رصيد أول المدة المرحل', 'F99_PRIOR_YEAR', 'ROLLOVER', 'NONE_BALANCE_FORWARD', 'OPENING_SPOT'),
  ('F10', 'Operational Additions / Capex Acquisitions', 'إضافات واستحواذات الفترة الرأسمالية', 'MANUAL_OR_INGESTED', 'INCREASE', 'INVESTING_ACTIVITIES', 'PERIOD_AVERAGE'),
  ('F20', 'Disposals / Write-offs / Amortizations', 'استبعادات وإطفاءات الفترة', 'MANUAL_OR_INGESTED', 'DECREASE', 'INVESTING_ACTIVITIES', 'PERIOD_AVERAGE'),
  ('F30', 'Transfers & Reclassifications', 'تحويلات وإعادة تصنيف', 'MANUAL_OR_INGESTED', 'NEUTRAL', 'NONE', 'PERIOD_AVERAGE'),
  ('F80', 'IAS 21 FX Translation / CTA', 'ترجمة العملات الأجنبية', 'SYSTEM_FX', 'CTA', 'FX_EFFECT', 'RESIDUAL'),
  ('F90', 'Consolidation Eliminations', 'استبعادات التوحيد', 'SYSTEM_ELIM', 'ELIMINATION', 'NONE', 'PERIOD_AVERAGE'),
  ('F99', 'Closing Balance (Carried Forward)', 'رصيد آخر المدة', 'COMPUTED', 'CLOSING', 'NONE', 'CLOSING_SPOT')
on conflict (flow_code) do nothing;

insert into account (code, name_en, name_ar, sac_type, statement, parent_code, order_seq, icp_required, flow_required, elim_target, zakat_relevance, normal_balance) values
  ('100000', 'Total Assets', 'إجمالي الأصول', 'AST', 'BALANCE_SHEET', NULL, 10, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('110000', 'Current Assets', 'الأصول المتداولة', 'AST', 'BALANCE_SHEET', '100000', 20, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('111000', 'Cash and Cash Equivalents', 'النقد وما في حكمه', 'AST', 'BALANCE_SHEET', '110000', 30, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('112000', 'Accounts Receivable - Third Party', 'العملاء والذمم المدينة التجارية', 'AST', 'BALANCE_SHEET', '110000', 40, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('112900', 'Allowance for Expected Credit Losses (IFRS 9)', 'مخصص الخسائر الائتمانية المتوقعة', 'AST', 'BALANCE_SHEET', '110000', 50, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('113000', 'Intercompany Receivables', 'ذمم مدينة - شركات شقيقة', 'AST', 'BALANCE_SHEET', '110000', 60, true, true, '212000', 'NON_DEDUCTIBLE', 'DEBIT'),
  ('114000', 'Inventory', 'المخزون السلعي', 'AST', 'BALANCE_SHEET', '110000', 70, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('120000', 'Non-Current Assets', 'الأصول غير المتداولة', 'AST', 'BALANCE_SHEET', '100000', 80, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('121000', 'Property, Plant & Equipment', 'الممتلكات والآلات والمعدات', 'AST', 'BALANCE_SHEET', '120000', 90, false, true, NULL, 'DEDUCTIBLE_CAPITAL_ASSET', 'DEBIT'),
  ('122000', 'Investments in Subsidiaries', 'الاستثمار في الشركات التابعة', 'AST', 'BALANCE_SHEET', '120000', 100, true, true, '310000', 'NON_DEDUCTIBLE', 'DEBIT'),
  ('123000', 'Goodwill', 'شهرة التوحيد المالي', 'AST', 'BALANCE_SHEET', '120000', 110, false, true, NULL, 'DEDUCTIBLE_CAPITAL_ASSET', 'DEBIT'),
  ('124000', 'Deferred Tax Asset (IAS 12 UPII)', 'أصل ضريبي مؤجل', 'AST', 'BALANCE_SHEET', '120000', 120, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('125000', 'Right-of-Use Assets (IFRS 16)', 'أصول حق الاستخدام', 'AST', 'BALANCE_SHEET', '120000', 130, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('200000', 'Total Liabilities', 'إجمالي الخصوم', 'LEQ', 'BALANCE_SHEET', NULL, 140, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('210000', 'Current Liabilities', 'الخصوم المتداولة', 'LEQ', 'BALANCE_SHEET', '200000', 150, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('211000', 'Accounts Payable - Third Party', 'الموردون والذمم الدائنة التجارية', 'LEQ', 'BALANCE_SHEET', '210000', 160, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('212000', 'Intercompany Payables', 'ذمم دائنة - شركات شقيقة', 'LEQ', 'BALANCE_SHEET', '210000', 170, true, true, '113000', 'NON_DEDUCTIBLE', 'CREDIT'),
  ('213000', 'Accrued Expenses & Other Current', 'مصروفات مستحقة وأخرى', 'LEQ', 'BALANCE_SHEET', '210000', 180, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('220000', 'Non-Current Liabilities', 'الخصوم غير المتداولة', 'LEQ', 'BALANCE_SHEET', '200000', 190, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('221000', 'Long-Term Bank Loans', 'قروض بنكية طويلة الأجل', 'LEQ', 'BALANCE_SHEET', '220000', 200, false, true, NULL, 'ZAKAT_BASE_ADDITION', 'CREDIT'),
  ('222000', 'Employees End of Service Benefits', 'مخصص مكافأة نهاية الخدمة', 'LEQ', 'BALANCE_SHEET', '220000', 210, false, true, NULL, 'ZAKAT_BASE_ADDITION', 'CREDIT'),
  ('223000', 'Deferred Tax Liability (IAS 12 PPA)', 'التزام ضريبي مؤجل', 'LEQ', 'BALANCE_SHEET', '220000', 220, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('224000', 'Lease Liabilities - Non-Current', 'التزامات عقود الإيجار', 'LEQ', 'BALANCE_SHEET', '220000', 230, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('300000', 'Total Equity', 'إجمالي حقوق الملكية', 'EQT', 'BALANCE_SHEET', NULL, 240, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('310000', 'Share Capital', 'رأس المال المدفوع', 'EQT', 'BALANCE_SHEET', '300000', 250, false, true, NULL, 'ZAKAT_BASE_ADDITION', 'CREDIT'),
  ('320000', 'Statutory Reserves', 'الاحتياطي النظامي', 'EQT', 'BALANCE_SHEET', '300000', 260, false, true, NULL, 'ZAKAT_BASE_ADDITION', 'CREDIT'),
  ('330000', 'Retained Earnings - Prior Years', 'الأرباح المبقاة', 'EQT', 'BALANCE_SHEET', '300000', 270, false, true, NULL, 'ZAKAT_BASE_ADDITION', 'CREDIT'),
  ('340000', 'Foreign Currency Translation Reserve (CTA)', 'احتياطي ترجمة العملات الأجنبية', 'EQT', 'BALANCE_SHEET', '300000', 280, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('345000', 'Actuarial Remeasurement Reserve (IAS 19 OCI)', 'احتياطي إعادة القياس الاكتواري', 'EQT', 'BALANCE_SHEET', '340000', 290, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('350000', 'Current Year Net Income (BS Link)', 'صافي ربح العام الحالي', 'EQT', 'BALANCE_SHEET', '300000', 300, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('360000', 'Non-Controlling Interests (NCI)', 'حقوق الملكية غير المسيطرة', 'EQT', 'BALANCE_SHEET', '300000', 310, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('400000', 'Revenue', 'الإيرادات', 'INC', 'INCOME_STATEMENT', NULL, 320, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('410000', 'Commercial Revenue - Third Party', 'إيرادات تجارية - أطراف خارجية', 'INC', 'INCOME_STATEMENT', '400000', 330, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('420000', 'Intercompany Revenue', 'إيرادات بين شركات المجموعة', 'INC', 'INCOME_STATEMENT', '400000', 340, true, true, '520000', 'NON_DEDUCTIBLE', 'CREDIT'),
  ('500000', 'Cost of Goods Sold (COGS)', 'تكلفة المبيعات', 'EXP', 'INCOME_STATEMENT', NULL, 350, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('510000', 'Third-Party Cost of Sales', 'تكلفة المبيعات - أطراف خارجية', 'EXP', 'INCOME_STATEMENT', '500000', 360, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('520000', 'Intercompany Cost of Sales', 'تكلفة مبيعات - شركات شقيقة', 'EXP', 'INCOME_STATEMENT', '500000', 370, true, true, '420000', 'NON_DEDUCTIBLE', 'DEBIT'),
  ('600000', 'Operating Expenses (OPEX)', 'المصاريف التشغيلية', 'EXP', 'INCOME_STATEMENT', NULL, 380, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('610000', 'General & Administrative Expenses', 'المصاريف العمومية والإدارية', 'EXP', 'INCOME_STATEMENT', '600000', 390, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('620000', 'Selling & Distribution Expenses', 'مصاريف البيع والتوزيع', 'EXP', 'INCOME_STATEMENT', '600000', 400, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('630000', 'Goodwill Impairment Loss (IAS 36)', 'خسارة اضمحلال الشهرة', 'EXP', 'INCOME_STATEMENT', '600000', 410, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('700000', 'Zakat and Income Tax Expense', 'مخصص الزكاة وضريبة الدخل', 'EXP', 'INCOME_STATEMENT', NULL, 420, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('705000', 'Deferred Tax Benefit / (Expense) - IAS 12', 'منفعة/مصروف ضريبي مؤجل', 'EXP', 'INCOME_STATEMENT', '700000', 430, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('710000', 'Intercompany & Clearing Account', 'حساب المقاصة بين الشركات', 'EXP', 'INCOME_STATEMENT', '700000', 440, false, true, NULL, 'NON_DEDUCTIBLE', 'DEBIT'),
  ('720000', 'Intercompany Dividend Income', 'إيرادات توزيعات أرباح بينية', 'INC', 'INCOME_STATEMENT', '700000', 450, true, true, '330000', 'NON_DEDUCTIBLE', 'CREDIT'),
  ('730000', 'Share of Profit / (Loss) of Associates (IAS 28)', 'حصة في أرباح الشركات الزميلة', 'INC', 'INCOME_STATEMENT', '700000', 460, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('740000', 'Bargain Purchase & Remeasurement Gain (IFRS 3)', 'أرباح الشراء بأقل من القيمة العادلة', 'INC', 'INCOME_STATEMENT', '700000', 470, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('800000', 'Net Income Attributable to Group', 'صافي الدخل العائد للمجموعة', 'INC', 'INCOME_STATEMENT', NULL, 480, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT'),
  ('810000', 'Net Income Attributable to NCI', 'صافي الدخل العائد للحقوق غير المسيطرة', 'INC', 'INCOME_STATEMENT', '800000', 490, false, true, NULL, 'NON_DEDUCTIBLE', 'CREDIT')
on conflict (code) do nothing;

insert into grid_value (account_code, year, period, currency, local_amount, fx_amount, elim_amount, consolidated_amount, entities) values
  ('100000', 2026, 'P09', 'SAR', 303742899.76, 0.0, -66869352.44, 236873547.32, '{"SA_HOLDING": 103272585.92, "RYD_TRADING": 42524005.97, "JED_LOGISTICS": 30374289.98, "US_GLOBAL": 36449147.97, "DXB_TECH": 24299431.98, "KENZ_HOLDING": 36449147.97, "KENZ_UAE": 18224573.99, "KENZ_INDIA": 12149715.99}'::jsonb),
  ('110000', 2026, 'P09', 'SAR', 153151400.11, 0.0, -6524999.66, 146626400.45, '{"SA_HOLDING": 52071476.04, "RYD_TRADING": 21441196.02, "JED_LOGISTICS": 15315140.01, "US_GLOBAL": 18378168.01, "DXB_TECH": 12252112.01, "KENZ_HOLDING": 18378168.01, "KENZ_UAE": 9189084.01, "KENZ_INDIA": 6126056.0}'::jsonb),
  ('111000', 2026, 'P09', 'SAR', 62539100.0, 0.0, 0.0, 62539100.0, '{"SA_HOLDING": 21263294.0, "RYD_TRADING": 8755474.0, "JED_LOGISTICS": 6253910.0, "US_GLOBAL": 7504692.0, "DXB_TECH": 5003128.0, "KENZ_HOLDING": 7504692.0, "KENZ_UAE": 3752346.0, "KENZ_INDIA": 2501564.0}'::jsonb),
  ('112000', 2026, 'P09', 'SAR', 58012300.0, 0.0, 0.0, 58012300.0, '{"SA_HOLDING": 19724182.0, "RYD_TRADING": 8121722.0, "JED_LOGISTICS": 5801230.0, "US_GLOBAL": 6961476.0, "DXB_TECH": 4640984.0, "KENZ_HOLDING": 6961476.0, "KENZ_UAE": 3480738.0, "KENZ_INDIA": 2320492.0}'::jsonb),
  ('112900', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('113000', 2026, 'P09', 'SAR', 6350000.0, 0.0, -6299999.66, 50000.34, '{"SA_HOLDING": 2159000.0, "RYD_TRADING": 889000.0, "JED_LOGISTICS": 635000.0, "US_GLOBAL": 762000.0, "DXB_TECH": 508000.0, "KENZ_HOLDING": 762000.0, "KENZ_UAE": 381000.0, "KENZ_INDIA": 254000.0}'::jsonb),
  ('114000', 2026, 'P09', 'SAR', 26250000.11, 0.0, -225000.0, 26025000.11, '{"SA_HOLDING": 8925000.04, "RYD_TRADING": 3675000.02, "JED_LOGISTICS": 2625000.01, "US_GLOBAL": 3150000.01, "DXB_TECH": 2100000.01, "KENZ_HOLDING": 3150000.01, "KENZ_UAE": 1575000.01, "KENZ_INDIA": 1050000.0}'::jsonb),
  ('120000', 2026, 'P09', 'SAR', 150591499.65, 0.0, -60344352.78, 90247146.87, '{"SA_HOLDING": 51201109.88, "RYD_TRADING": 21082809.95, "JED_LOGISTICS": 15059149.97, "US_GLOBAL": 18070979.96, "DXB_TECH": 12047319.97, "KENZ_HOLDING": 18070979.96, "KENZ_UAE": 9035489.98, "KENZ_INDIA": 6023659.99}'::jsonb),
  ('121000', 2026, 'P09', 'SAR', 79341499.65, 0.0, 0.0, 79341499.65, '{"SA_HOLDING": 26976109.88, "RYD_TRADING": 11107809.95, "JED_LOGISTICS": 7934149.97, "US_GLOBAL": 9520979.96, "DXB_TECH": 6347319.97, "KENZ_HOLDING": 9520979.96, "KENZ_UAE": 4760489.98, "KENZ_INDIA": 3173659.99}'::jsonb),
  ('122000', 2026, 'P09', 'SAR', 71250000.0, 0.0, -71250000.0, 0.0, '{"SA_HOLDING": 24225000.0, "RYD_TRADING": 9975000.0, "JED_LOGISTICS": 7125000.0, "US_GLOBAL": 8550000.0, "DXB_TECH": 5700000.0, "KENZ_HOLDING": 8550000.0, "KENZ_UAE": 4275000.0, "KENZ_INDIA": 2850000.0}'::jsonb),
  ('123000', 2026, 'P09', 'SAR', 0.0, 0.0, 10905647.22, 10905647.22, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('124000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('125000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('200000', 2026, 'P09', 'SAR', -72150429.66, 0.0, 6297429.66, -65853000.0, '{"SA_HOLDING": -24531146.08, "RYD_TRADING": -10101060.15, "JED_LOGISTICS": -7215042.97, "US_GLOBAL": -8658051.56, "DXB_TECH": -5772034.37, "KENZ_HOLDING": -8658051.56, "KENZ_UAE": -4329025.78, "KENZ_INDIA": -2886017.19}'::jsonb),
  ('210000', 2026, 'P09', 'SAR', -43650429.66, 0.0, 6297429.66, -37353000.0, '{"SA_HOLDING": -14841146.08, "RYD_TRADING": -6111060.15, "JED_LOGISTICS": -4365042.97, "US_GLOBAL": -5238051.56, "DXB_TECH": -3492034.37, "KENZ_HOLDING": -5238051.56, "KENZ_UAE": -2619025.78, "KENZ_INDIA": -1746017.19}'::jsonb),
  ('211000', 2026, 'P09', 'SAR', -37353000.0, 0.0, 0.0, -37353000.0, '{"SA_HOLDING": -12700020.0, "RYD_TRADING": -5229420.0, "JED_LOGISTICS": -3735300.0, "US_GLOBAL": -4482360.0, "DXB_TECH": -2988240.0, "KENZ_HOLDING": -4482360.0, "KENZ_UAE": -2241180.0, "KENZ_INDIA": -1494120.0}'::jsonb),
  ('212000', 2026, 'P09', 'SAR', -6297429.66, 0.0, 6297429.66, 0.0, '{"SA_HOLDING": -2141126.08, "RYD_TRADING": -881640.15, "JED_LOGISTICS": -629742.97, "US_GLOBAL": -755691.56, "DXB_TECH": -503794.37, "KENZ_HOLDING": -755691.56, "KENZ_UAE": -377845.78, "KENZ_INDIA": -251897.19}'::jsonb),
  ('213000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('220000', 2026, 'P09', 'SAR', -28500000.0, 0.0, 0.0, -28500000.0, '{"SA_HOLDING": -9690000.0, "RYD_TRADING": -3990000.0, "JED_LOGISTICS": -2850000.0, "US_GLOBAL": -3420000.0, "DXB_TECH": -2280000.0, "KENZ_HOLDING": -3420000.0, "KENZ_UAE": -1710000.0, "KENZ_INDIA": -1140000.0}'::jsonb),
  ('221000', 2026, 'P09', 'SAR', -25000000.0, 0.0, 0.0, -25000000.0, '{"SA_HOLDING": -8500000.0, "RYD_TRADING": -3500000.0, "JED_LOGISTICS": -2500000.0, "US_GLOBAL": -3000000.0, "DXB_TECH": -2000000.0, "KENZ_HOLDING": -3000000.0, "KENZ_UAE": -1500000.0, "KENZ_INDIA": -1000000.0}'::jsonb),
  ('222000', 2026, 'P09', 'SAR', -3500000.0, 0.0, 0.0, -3500000.0, '{"SA_HOLDING": -1190000.0, "RYD_TRADING": -490000.0, "JED_LOGISTICS": -350000.0, "US_GLOBAL": -420000.0, "DXB_TECH": -280000.0, "KENZ_HOLDING": -420000.0, "KENZ_UAE": -210000.0, "KENZ_INDIA": -140000.0}'::jsonb),
  ('223000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('224000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('300000', 2026, 'P09', 'SAR', -231527170.1, -65300.0, 60571922.78, -171020547.32, '{"SA_HOLDING": -78719237.83, "RYD_TRADING": -32413803.81, "JED_LOGISTICS": -23152717.01, "US_GLOBAL": -27783260.41, "DXB_TECH": -18522173.61, "KENZ_HOLDING": -27783260.41, "KENZ_UAE": -13891630.21, "KENZ_INDIA": -9261086.8}'::jsonb),
  ('310000', 2026, 'P09', 'SAR', -142665499.56, 0.0, 62665499.56, -80000000.0, '{"SA_HOLDING": -48506269.85, "RYD_TRADING": -19973169.94, "JED_LOGISTICS": -14266549.96, "US_GLOBAL": -17119859.95, "DXB_TECH": -11413239.96, "KENZ_HOLDING": -17119859.95, "KENZ_UAE": -8559929.97, "KENZ_INDIA": -5706619.98}'::jsonb),
  ('320000', 2026, 'P09', 'SAR', -15000000.0, 0.0, 0.0, -15000000.0, '{"SA_HOLDING": -5100000.0, "RYD_TRADING": -2100000.0, "JED_LOGISTICS": -1500000.0, "US_GLOBAL": -1800000.0, "DXB_TECH": -1200000.0, "KENZ_HOLDING": -1800000.0, "KENZ_UAE": -900000.0, "KENZ_INDIA": -600000.0}'::jsonb),
  ('330000', 2026, 'P09', 'SAR', -46766800.0, 0.0, 2633800.44, -44132999.56, '{"SA_HOLDING": -15900712.0, "RYD_TRADING": -6547352.0, "JED_LOGISTICS": -4676680.0, "US_GLOBAL": -5612016.0, "DXB_TECH": -3741344.0, "KENZ_HOLDING": -5612016.0, "KENZ_UAE": -2806008.0, "KENZ_INDIA": -1870672.0}'::jsonb),
  ('340000', 2026, 'P09', 'SAR', 0.0, -65300.0, 89777.78, 24477.78, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('345000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('350000', 2026, 'P09', 'SAR', -27094870.54, 0.0, 1128062.5, -25966808.04, '{"SA_HOLDING": -9212255.98, "RYD_TRADING": -3793281.88, "JED_LOGISTICS": -2709487.05, "US_GLOBAL": -3251384.46, "DXB_TECH": -2167589.64, "KENZ_HOLDING": -3251384.46, "KENZ_UAE": -1625692.23, "KENZ_INDIA": -1083794.82}'::jsonb),
  ('360000', 2026, 'P09', 'SAR', 0.0, 0.0, -5945217.5, -5945217.5, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('400000', 2026, 'P09', 'SAR', -124402644.73, 0.0, 1344444.44, -123058200.29, '{"SA_HOLDING": -42296899.21, "RYD_TRADING": -17416370.26, "JED_LOGISTICS": -12440264.47, "US_GLOBAL": -14928317.37, "DXB_TECH": -9952211.58, "KENZ_HOLDING": -14928317.37, "KENZ_UAE": -7464158.68, "KENZ_INDIA": -4976105.79}'::jsonb),
  ('410000', 2026, 'P09', 'SAR', -123058200.29, 0.0, 0.0, -123058200.29, '{"SA_HOLDING": -41839788.1, "RYD_TRADING": -17228148.04, "JED_LOGISTICS": -12305820.03, "US_GLOBAL": -14766984.03, "DXB_TECH": -9844656.02, "KENZ_HOLDING": -14766984.03, "KENZ_UAE": -7383492.02, "KENZ_INDIA": -4922328.01}'::jsonb),
  ('420000', 2026, 'P09', 'SAR', -1344444.44, 0.0, 1344444.44, 0.0, '{"SA_HOLDING": -457111.11, "RYD_TRADING": -188222.22, "JED_LOGISTICS": -134444.44, "US_GLOBAL": -161333.33, "DXB_TECH": -107555.56, "KENZ_HOLDING": -161333.33, "KENZ_UAE": -80666.67, "KENZ_INDIA": -53777.78}'::jsonb),
  ('500000', 2026, 'P09', 'SAR', 62701429.75, 0.0, -1116874.44, 61584555.31, '{"SA_HOLDING": 21318486.12, "RYD_TRADING": 8778200.17, "JED_LOGISTICS": 6270142.98, "US_GLOBAL": 7524171.57, "DXB_TECH": 5016114.38, "KENZ_HOLDING": 7524171.57, "KENZ_UAE": 3762085.78, "KENZ_INDIA": 2508057.19}'::jsonb),
  ('510000', 2026, 'P09', 'SAR', 61359555.31, 0.0, 225000.0, 61584555.31, '{"SA_HOLDING": 20862248.81, "RYD_TRADING": 8590337.74, "JED_LOGISTICS": 6135955.53, "US_GLOBAL": 7363146.64, "DXB_TECH": 4908764.42, "KENZ_HOLDING": 7363146.64, "KENZ_UAE": 3681573.32, "KENZ_INDIA": 2454382.21}'::jsonb),
  ('520000', 2026, 'P09', 'SAR', 1341874.44, 0.0, -1341874.44, 0.0, '{"SA_HOLDING": 456237.31, "RYD_TRADING": 187862.42, "JED_LOGISTICS": 134187.44, "US_GLOBAL": 161024.93, "DXB_TECH": 107349.96, "KENZ_HOLDING": 161024.93, "KENZ_UAE": 80512.47, "KENZ_INDIA": 53674.98}'::jsonb),
  ('600000', 2026, 'P09', 'SAR', 34606344.44, 0.0, 0.0, 34606344.44, '{"SA_HOLDING": 11766157.11, "RYD_TRADING": 4844888.22, "JED_LOGISTICS": 3460634.44, "US_GLOBAL": 4152761.33, "DXB_TECH": 2768507.56, "KENZ_HOLDING": 4152761.33, "KENZ_UAE": 2076380.67, "KENZ_INDIA": 1384253.78}'::jsonb),
  ('610000', 2026, 'P09', 'SAR', 34606344.44, 0.0, 0.0, 34606344.44, '{"SA_HOLDING": 11766157.11, "RYD_TRADING": 4844888.22, "JED_LOGISTICS": 3460634.44, "US_GLOBAL": 4152761.33, "DXB_TECH": 2768507.56, "KENZ_HOLDING": 4152761.33, "KENZ_UAE": 2076380.67, "KENZ_INDIA": 1384253.78}'::jsonb),
  ('620000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('630000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('700000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('705000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('710000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('720000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('730000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('740000', 2026, 'P09', 'SAR', 0.0, 0.0, 0.0, 0.0, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb),
  ('800000', 2026, 'P09', 'SAR', -27094870.54, 0.0, 1128062.5, -25966808.04, '{"SA_HOLDING": -9212255.98, "RYD_TRADING": -3793281.88, "JED_LOGISTICS": -2709487.05, "US_GLOBAL": -3251384.46, "DXB_TECH": -2167589.64, "KENZ_HOLDING": -3251384.46, "KENZ_UAE": -1625692.23, "KENZ_INDIA": -1083794.82}'::jsonb),
  ('810000', 2026, 'P09', 'SAR', 0.0, 0.0, 900492.5, 900492.5, '{"SA_HOLDING": 0.0, "RYD_TRADING": 0.0, "JED_LOGISTICS": 0.0, "US_GLOBAL": 0.0, "DXB_TECH": 0.0, "KENZ_HOLDING": 0.0, "KENZ_UAE": 0.0, "KENZ_INDIA": 0.0}'::jsonb)
on conflict (account_code,year,period,currency) do nothing;

insert into fx_rate (id, from_currency, to_currency, year, period, closing_spot, period_average_ptd, ytd_average, historical, is_pegged, source, quotation, last_updated) values
  ('FX-AED', 'AED', 'SAR', 2026, 'P09', 1.021, 1.021, 1.021, 1.021, true, 'GCC_CENTRAL_BANK_AGREEMENT', 'DIRECT', '2026-09-30 16:00:00'),
  ('FX-EUR', 'EUR', 'SAR', 2026, 'P09', 4.085, 4.042, 4.021, 3.98, false, 'EXTERNAL_FOREX_EXCHANGE_API', 'DIRECT', '2026-09-30 17:15:22'),
  ('FX-GBP', 'GBP', 'SAR', 2026, 'P09', 4.882, 4.825, 4.795, 4.75, false, 'EXTERNAL_FOREX_EXCHANGE_API', 'DIRECT', '2026-09-30 17:15:22'),
  ('FX-INR', 'INR', 'SAR', 2026, 'P09', 0.0442, 0.0445, 0.0448, 0.045, false, 'EXTERNAL_FOREX_EXCHANGE_API', 'DIRECT', '2026-09-30 17:15:22'),
  ('FX-JPY', 'JPY', 'SAR', 2026, 'P09', 0.0252, 0.0249, 0.0247, 0.026, false, 'EXTERNAL_FOREX_EXCHANGE_API', 'DIRECT', '2026-09-30 17:15:22'),
  ('FX-USD', 'USD', 'SAR', 2026, 'P09', 3.75, 3.75, 3.75, 3.75, true, 'SAMA_OFFICIAL_FIXED_PEG', 'DIRECT', '2026-09-30 16:00:00')
on conflict (id) do nothing;

insert into fx_setting (id, config) values (1, '{"active_method": "IAS_21_FLOW_BASED", "period_methods": {"2026.P09": "IAS_21_FLOW_BASED"}, "group_presentation_currency": "SAR", "cta_balance_sheet_account": "340000", "cta_pl_difference_account": "710000", "opening_flow_code": "F00", "movement_flow_code": "F10", "cta_flow_code": "F80", "closing_flow_code": "F99", "account_rate_rules": [{"account_type": "AST", "statement": "BALANCE_SHEET", "rate_type": "CLOSING_SPOT", "rate_label": "Closing Spot (CR)", "time_basis": "POINT_IN_TIME", "time_label": "Period End", "diff_target": "340000"}, {"account_type": "LEQ", "statement": "BALANCE_SHEET", "rate_type": "CLOSING_SPOT", "rate_label": "Closing Spot (CR)", "time_basis": "POINT_IN_TIME", "time_label": "Period End", "diff_target": "340000"}, {"account_type": "EQT", "statement": "BALANCE_SHEET", "rate_type": "HISTORICAL", "rate_label": "Historical", "time_basis": "HISTORICAL", "time_label": "Acquisition", "diff_target": "340000"}, {"account_type": "INC", "statement": "INCOME_STATEMENT", "rate_type": "PERIOD_AVERAGE", "rate_label": "Average (AR)", "time_basis": "PERIOD", "time_label": "PTD Avg", "diff_target": "710000"}, {"account_type": "EXP", "statement": "INCOME_STATEMENT", "rate_type": "PERIOD_AVERAGE", "rate_label": "Average (AR)", "time_basis": "PERIOD", "time_label": "PTD Avg", "diff_target": "710000"}, {"account_type": "CTA", "statement": "BALANCE_SHEET", "rate_type": "RESIDUAL", "rate_label": "Residual Plug", "time_basis": "RESIDUAL", "time_label": "Balancing", "diff_target": "340000"}], "auto_sync_interval_hours": 1, "last_sync_timestamp": "2026-09-30 17:15:22", "last_sync_status": "SUCCESS"}'::jsonb) on conflict (id) do nothing;

insert into icmr_match (year, period, seller_entity, buyer_entity, type, seller_account, buyer_account, seller_reported_sar, buyer_reported_sar, variance_sar, status, ai_explanation) values
  (2026, 'P09', 'JED_LOGISTICS', 'DXB_TECH', 'TRADE_RECEIVABLE_PAYABLE', '113000', '212000', 850000.0, 847430.0, 2570.0, 'VARIANCE_WITHIN_TOLERANCE', 'COMMERCIAL_TIMING_VARIANCE within group tolerance (5,000). Auto-cleared to Account 710000.'),
  (2026, 'P09', 'KENZ_HOLDING', 'KENZ_UAE', 'TRADE_RECEIVABLE_PAYABLE', '113000', '212000', 1000000.0, 949999.66, 50000.34, 'DISPUTED', 'Disputed variance of 50,000.34 SAR exceeds tolerance (TRADE_RECEIVABLE_PAYABLE).'),
  (2026, 'P09', 'SA_HOLDING', 'RYD_TRADING', 'LOAN_RECEIVABLE', '113000', '212000', 4500000.0, 4500000.0, 0.0, 'MATCHED', 'Perfect match (4,500,000.00 SAR). Bilateral AR/AP verified from source ledgers.'),
  (2026, 'P09', 'JED_LOGISTICS', 'DXB_TECH', 'TRADE_REVENUE_COGS', '420000', '520000', 850000.0, 847430.0, 2570.0, 'VARIANCE_WITHIN_TOLERANCE', 'Reconciled at IAS 21 Average rate; variance 2,570.00 SAR.'),
  (2026, 'P09', 'KENZ_INDIA', 'KENZ_UAE', 'TRADE_REVENUE_COGS', '420000', '520000', 494444.44, 494444.44, 0.0, 'MATCHED', 'Reconciled at IAS 21 Average rate; variance 0.00 SAR.')
on conflict (id) do nothing;

insert into elimination_rule (rule_id, name, active, dr, cr, clearing, tolerance) values
  ('RULE_ELIM_AR_AP', 'Intercompany Trade Payables & Receivables Elimination', true, '212000', '113000', '710000', 5000.0),
  ('RULE_ELIM_REV_COGS', 'Intercompany Revenue & Cost of Sales Elimination', true, '420000', '520000', '710000', 5000.0),
  ('RULE_ELIM_LOANS', 'Intercompany Bilateral Financing & Loan Elimination', true, '212000', '113000', '710000', 0.0),
  ('RULE_ELIM_UPII', 'Unrealized Profit in Ending Inventory & Fixed Assets (UPII)', true, '510000', '114000', NULL, 0.0),
  ('RULE_ELIM_DIVIDENDS', 'Intercompany Dividend Income & Distribution Elimination', true, '720000', '330000', NULL, 0.0)
on conflict (rule_id) do nothing;

insert into elimination_voucher (voucher_id, year, period, rule_id, entities, debit, credit, status) values
  ('ELIM-2026-P09-001', 2026, 'P09', 'RULE_ELIM_AR_AP', 'JED_LOGISTICS <-> DXB_TECH', 850000.0, 850000.0, 'POSTED_BALANCED_AUTO_CLEARED'),
  ('ELIM-2026-P09-002', 2026, 'P09', 'RULE_ELIM_AR_AP', 'KENZ_HOLDING <-> KENZ_UAE', 949999.66, 949999.66, 'POSTED_MATCHED_PORTION_DISPUTED_VARIANCE'),
  ('ELIM-2026-P09-003', 2026, 'P09', 'RULE_ELIM_LOANS', 'SA_HOLDING <-> RYD_TRADING', 4500000.0, 4500000.0, 'POSTED_BALANCED'),
  ('ELIM-2026-P09-004', 2026, 'P09', 'RULE_ELIM_REV_COGS', 'JED_LOGISTICS <-> DXB_TECH', 850000.0, 850000.0, 'POSTED_BALANCED_AUTO_CLEARED'),
  ('ELIM-2026-P09-005', 2026, 'P09', 'RULE_ELIM_REV_COGS', 'KENZ_INDIA <-> KENZ_UAE', 494444.44, 494444.44, 'POSTED_BALANCED'),
  ('ELIM-2026-P09-006', 2026, 'P09', 'RULE_ELIM_UPII', 'JED_LOGISTICS <-> RYD_TRADING', 125000.0, 125000.0, 'POSTED_BALANCED'),
  ('ELIM-2026-P09-007', 2026, 'P09', 'RULE_ELIM_UPII', 'KENZ_INDIA <-> KENZ_UAE', 100000.0, 100000.0, 'POSTED_BALANCED')
on conflict (voucher_id) do nothing;

insert into upii_item (upi_code, year, period, buyer, seller, ending_stock, margin_pct, eliminated, subsequent_rule) values
  ('UPI-001', 2026, 'P09', 'RYD_TRADING', 'JED_LOGISTICS', 833333.33, 15.0, 125000.0, 'Auto-reversed to Retained Earnings in P10 once sold externally.'),
  ('UPI-002', 2026, 'P09', 'KENZ_UAE', 'KENZ_INDIA', 500000.0, 20.0, 100000.0, 'Auto-reversed to Retained Earnings in P10 once sold externally.')
on conflict (upi_code) do nothing;

insert into validation_rule (rule_id, name, rule_type, threshold, formula, active) values
  ('VAL_BS_ZERO', 'Balance Sheet Zero Equilibrium Check', 'BUILTIN', 0.0, '', true),
  ('VAL_IC_BALANCE', 'Intercompany Revenue/COGS Elimination', 'BUILTIN', 2570.0, '', true),
  ('VAL_COI_EQUITY', 'IFRS 10 Investment Elim / Goodwill / NCI', 'BUILTIN', 0.0, '', true),
  ('VAL_FX_CTA', 'IAS 21 CTA Reconciliation', 'BUILTIN', 0.0, '', true),
  ('VAL_ZAKAT', 'ZATCA Zakat Base Integrity', 'BUILTIN', 0.0, '', true),
  ('VAL_IC_BS_ELIM', 'IC Balance Sheet Residual', 'BUILTIN', 50000.34, '', true)
on conflict (rule_id) do nothing;

insert into workflow_template (id, name, name_ar, category, description, is_active, require_sod) values
  ('WF-MONTHLY-CLOSE', 'Monthly Statutory Consolidation Close', 'إقفال التوحيد الشهري', 'PERIOD_CLOSE', 'End-to-end 4-stage IFRS 10 / SOCPA statutory consolidation approval workflow.', true, true),
  ('WF-JOURNAL-APPROVAL', 'Manual Top-Side Journal Approval (SOX 404)', 'اعتماد القيود اليدوية', 'JOURNAL_APPROVAL', 'Strict dual-control Maker-Checker approval pipeline.', true, true),
  ('WF-IC-DISPUTE', 'Intercompany Variance & Dispute Escalation', 'تصعيد نزاعات الأرصدة البينية', 'ICMR_DISPUTE', 'Resolves bilateral intercompany mismatches exceeding group tolerance.', true, false)
on conflict (id) do nothing;

insert into workflow_stage (template_id, stage_id, stage_order, name, assigned_role, action_type, sla_hours, auto_gate, require_comment) values
  ('WF-MONTHLY-CLOSE', 'S1', 1, 'Entity Trial Balance Submission', 'Subsidiary Accountant', 'SUBMIT', 24, 'TB_BALANCED', false),
  ('WF-MONTHLY-CLOSE', 'S2', 2, 'FX Translation & ICMR Reconciliation', 'Group Financial Controller', 'REVIEW', 24, 'ICMR_TOLERANCE', true),
  ('WF-MONTHLY-CLOSE', 'S3', 3, 'Eliminations, COI & Statutory Review', 'Group Financial Controller', 'APPROVE', 48, 'BS_ZERO_EQUILIBRIUM', true),
  ('WF-MONTHLY-CLOSE', 'S4', 4, 'Executive Sign-Off & Period Lock', 'Super Administrator', 'LOCK', 24, 'BS_ZERO_EQUILIBRIUM', true),
  ('WF-JOURNAL-APPROVAL', 'S1', 1, 'Maker Draft & Balance Verification', 'Subsidiary Accountant', 'SUBMIT', 12, 'TB_BALANCED', false),
  ('WF-JOURNAL-APPROVAL', 'S2', 2, 'Controller Independent Review & Post', 'Group Financial Controller', 'APPROVE', 24, 'NONE', true),
  ('WF-IC-DISPUTE', 'S1', 1, 'Counterparty Evidence Upload', 'Subsidiary Accountant', 'SUBMIT', 24, 'NONE', true),
  ('WF-IC-DISPUTE', 'S2', 2, 'Group Controller Resolution Sign-Off', 'Group Financial Controller', 'APPROVE', 24, 'ICMR_TOLERANCE', true)
on conflict DO NOTHING;

insert into api_connector (id, system, protocol, auth, endpoint, status) values
  ('CONN-FUSION', 'Oracle Fusion Cloud Financials (GL)', 'REST', 'OAUTH2', 'https://fa-espm-saasfaprod1.fa.ocs.oraclecloud.com/fscmRestApi/resources/latest/ledgerBalances', 'CONFIGURED_STANDBY'),
  ('CONN-S4HANA', 'SAP S/4HANA Cloud (RISE with SAP)', 'ODATA_V4', 'OAUTH2', 'https://my300120.s4hana.ondemand.com/sap/opu/odata4/sap/api_trial_balance_srv', 'CONFIGURED_STANDBY')
on conflict (id) do nothing;

insert into tenant (id, name, is_default, currency, standard, status) values
  ('TEN-001', 'Kenz EPM Primary Holding Group', true, 'SAR', 'IFRS 10 / SOCPA / ZATCA', 'ACTIVE')
on conflict (id) do nothing;

insert into zakat_schedule (year, period, reference, status, currency, consolidated_zakat_base, estimated_zakat_hijri, estimated_zakat_gregorian, additions, deductions) values
  (2026, 'P09', 'SA-ZATCA-HOLDING-2026', 'READY_FOR_AUDIT', 'SAR', 109273400.45, 2731835.01, 2796550.58, '{"total_additions_sar": 199520547.32, "share_capital_sar": 80000000.0, "statutory_reserves_sar": 15000000.0, "retained_earnings_sar": 44132999.56, "current_year_net_profit_sar": 25966808.04, "nci_equity_sar": 5945217.5, "long_term_loans_sar": 25000000.0, "eosb_provisions_sar": 3500000.0}'::jsonb, '{"total_deductions_sar": 90247146.87, "net_ppe_sar": 79341499.65, "goodwill_sar": 10905647.22, "intercompany_investments_deducted_via_elimination_sar": 71250000.0}'::jsonb)
on conflict (year,period) do nothing;

insert into model_dimension (key, name, pk, members) values
  ('dim_entity', 'Legal Entity & Scope', 'code', 5),
  ('dim_account', 'Chart of Accounts', 'code', 18),
  ('dim_icp', 'Intercompany Partner', 'icp_code', 6),
  ('dim_flow', 'Movement & Cash Flow', 'flow_code', 5),
  ('dim_audit_layer', 'Audit Layer & Origin', 'layer_code', 6),
  ('dim_time', 'Fiscal Time & Period', 'period_code', 14)
on conflict (key) do nothing;
