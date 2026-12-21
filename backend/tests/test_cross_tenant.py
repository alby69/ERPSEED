import pytest
from backend import create_app
from flask import json

pytest_plugins = ["backend.tests.conftest"]

# Auto-generated cross-tenant isolation tests
# Generated from 130 routes (no path converters)
# Run with: python -m pytest backend/tests/test_cross_tenant.py -q --disable-warnings

# Each test checks three scenarios for one route:
#   1. Coherent JWT tenant → 200
#   2. Incoherent X-Tenant-ID header → not 500
#   3. No tenant (no auth) → 200, 401, or 403 (not 500)

def test_cross_tenant__api_v1_accounting_accounts(client, auth_headers):
    """Cross-tenant isolation for /api/v1/accounting/accounts."""
    resp_coherent = client.get("/api/v1/accounting/accounts", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/accounting/accounts", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/accounting/accounts")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_accounting_coa(client, auth_headers):
    """Cross-tenant isolation for /api/v1/accounting/coa."""
    resp_coherent = client.get("/api/v1/accounting/coa", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/accounting/coa", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/accounting/coa")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_accounting_invoices(client, auth_headers):
    """Cross-tenant isolation for /api/v1/accounting/invoices."""
    resp_coherent = client.get("/api/v1/accounting/invoices", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/accounting/invoices", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/accounting/invoices")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_accounting_journal(client, auth_headers):
    """Cross-tenant isolation for /api/v1/accounting/journal."""
    resp_coherent = client.get("/api/v1/accounting/journal", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/accounting/journal", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/accounting/journal")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_accounting_reports_trial_balance(client, auth_headers):
    """Cross-tenant isolation for /api/v1/accounting/reports/trial-balance."""
    resp_coherent = client.get("/api/v1/accounting/reports/trial-balance", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/accounting/reports/trial-balance", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/accounting/reports/trial-balance")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_ai_capabilities(client, auth_headers):
    """Cross-tenant isolation for /api/v1/ai/capabilities/."""
    resp_coherent = client.get("/api/v1/ai/capabilities/", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/ai/capabilities/", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/ai/capabilities/")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_ai_conversations(client, auth_headers):
    """Cross-tenant isolation for /api/v1/ai/conversations."""
    resp_coherent = client.get("/api/v1/ai/conversations", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/ai/conversations", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/ai/conversations")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_ai_models(client, auth_headers):
    """Cross-tenant isolation for /api/v1/ai/models."""
    resp_coherent = client.get("/api/v1/ai/models", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/ai/models", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/ai/models")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_analytics_chart_libraries(client, auth_headers):
    """Cross-tenant isolation for /api/v1/analytics/chart-libraries."""
    resp_coherent = client.get("/api/v1/analytics/chart-libraries", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/analytics/chart-libraries", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/analytics/chart-libraries")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_analytics_chart_libraries_defaul(client, auth_headers):
    """Cross-tenant isolation for /api/v1/analytics/chart-libraries/default."""
    resp_coherent = client.get("/api/v1/analytics/chart-libraries/default", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/analytics/chart-libraries/default", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/analytics/chart-libraries/default")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_analytics_sys_charts(client, auth_headers):
    """Cross-tenant isolation for /api/v1/analytics/sys-charts."""
    resp_coherent = client.get("/api/v1/analytics/sys-charts", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/analytics/sys-charts", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/analytics/sys-charts")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_analytics_sys_dashboards(client, auth_headers):
    """Cross-tenant isolation for /api/v1/analytics/sys-dashboards."""
    resp_coherent = client.get("/api/v1/analytics/sys-dashboards", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/analytics/sys-dashboards", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/analytics/sys-dashboards")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_audit_logs(client, auth_headers):
    """Cross-tenant isolation for /api/v1/audit-logs."""
    resp_coherent = client.get("/api/v1/audit-logs", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/audit-logs", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/audit-logs")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_builder_archetypes(client, auth_headers):
    """Cross-tenant isolation for /api/v1/builder/archetypes."""
    resp_coherent = client.get("/api/v1/builder/archetypes", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/builder/archetypes", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/builder/archetypes")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_component_registry(client, auth_headers):
    """Cross-tenant isolation for /api/v1/component-registry."""
    resp_coherent = client.get("/api/v1/component-registry", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/component-registry", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/component-registry")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_comuni(client, auth_headers):
    """Cross-tenant isolation for /api/v1/comuni."""
    resp_coherent = client.get("/api/v1/comuni", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/comuni", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/comuni")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_comuni_geo(client, auth_headers):
    """Cross-tenant isolation for /api/v1/comuni-geo."""
    resp_coherent = client.get("/api/v1/comuni-geo", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/comuni-geo", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/comuni-geo")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_comuni_province(client, auth_headers):
    """Cross-tenant isolation for /api/v1/comuni/province."""
    resp_coherent = client.get("/api/v1/comuni/province", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/comuni/province", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/comuni/province")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_comuni_regioni(client, auth_headers):
    """Cross-tenant isolation for /api/v1/comuni/regioni."""
    resp_coherent = client.get("/api/v1/comuni/regioni", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/comuni/regioni", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/comuni/regioni")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_comuni_stats(client, auth_headers):
    """Cross-tenant isolation for /api/v1/comuni/stats."""
    resp_coherent = client.get("/api/v1/comuni/stats", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/comuni/stats", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/comuni/stats")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_contatti(client, auth_headers):
    """Cross-tenant isolation for /api/v1/contatti."""
    resp_coherent = client.get("/api/v1/contatti", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/contatti", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/contatti")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_contracts(client, auth_headers):
    """Cross-tenant isolation for /api/v1/contracts."""
    resp_coherent = client.get("/api/v1/contracts", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/contracts", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/contracts")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_crm_leads(client, auth_headers):
    """Cross-tenant isolation for /api/v1/crm/leads."""
    resp_coherent = client.get("/api/v1/crm/leads", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/crm/leads", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/crm/leads")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_crm_opportunities(client, auth_headers):
    """Cross-tenant isolation for /api/v1/crm/opportunities."""
    resp_coherent = client.get("/api/v1/crm/opportunities", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/crm/opportunities", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/crm/opportunities")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_crm_pipeline_summary(client, auth_headers):
    """Cross-tenant isolation for /api/v1/crm/pipeline-summary."""
    resp_coherent = client.get("/api/v1/crm/pipeline-summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/crm/pipeline-summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/crm/pipeline-summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_custom_modules(client, auth_headers):
    """Cross-tenant isolation for /api/v1/custom-modules."""
    resp_coherent = client.get("/api/v1/custom-modules", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/custom-modules", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/custom-modules")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_dashboards_dashboard_kpi(client, auth_headers):
    """Cross-tenant isolation for /api/v1/dashboards/dashboard/kpi."""
    resp_coherent = client.get("/api/v1/dashboards/dashboard/kpi", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/dashboards/dashboard/kpi", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/dashboards/dashboard/kpi")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_dashboards_dashboard_purchases_s(client, auth_headers):
    """Cross-tenant isolation for /api/v1/dashboards/dashboard/purchases-summary."""
    resp_coherent = client.get("/api/v1/dashboards/dashboard/purchases-summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/dashboards/dashboard/purchases-summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/dashboards/dashboard/purchases-summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_dashboards_dashboard_recent_purc(client, auth_headers):
    """Cross-tenant isolation for /api/v1/dashboards/dashboard/recent-purchases."""
    resp_coherent = client.get("/api/v1/dashboards/dashboard/recent-purchases", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/dashboards/dashboard/recent-purchases", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/dashboards/dashboard/recent-purchases")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_dashboards_dashboard_recent_sale(client, auth_headers):
    """Cross-tenant isolation for /api/v1/dashboards/dashboard/recent-sales."""
    resp_coherent = client.get("/api/v1/dashboards/dashboard/recent-sales", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/dashboards/dashboard/recent-sales", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/dashboards/dashboard/recent-sales")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_dashboards_dashboard_sales_summa(client, auth_headers):
    """Cross-tenant isolation for /api/v1/dashboards/dashboard/sales-summary."""
    resp_coherent = client.get("/api/v1/dashboards/dashboard/sales-summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/dashboards/dashboard/sales-summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/dashboards/dashboard/sales-summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_global_search(client, auth_headers):
    """Cross-tenant isolation for /api/v1/global/search."""
    resp_coherent = client.get("/api/v1/global/search", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/global/search", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/global/search")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_goods_receipts(client, auth_headers):
    """Cross-tenant isolation for /api/v1/goods-receipts."""
    resp_coherent = client.get("/api/v1/goods-receipts", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/goods-receipts", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/goods-receipts")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_attendance(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/attendance."""
    resp_coherent = client.get("/api/v1/hr/attendance", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/attendance", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/attendance")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_certifications(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/certifications."""
    resp_coherent = client.get("/api/v1/hr/certifications", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/certifications", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/certifications")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_courses(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/courses."""
    resp_coherent = client.get("/api/v1/hr/courses", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/courses", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/courses")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_departments(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/departments."""
    resp_coherent = client.get("/api/v1/hr/departments", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/departments", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/departments")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_employees(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/employees."""
    resp_coherent = client.get("/api/v1/hr/employees", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/employees", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/employees")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_leave(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/leave."""
    resp_coherent = client.get("/api/v1/hr/leave", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/leave", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/leave")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_payroll_periods(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/payroll-periods."""
    resp_coherent = client.get("/api/v1/hr/payroll-periods", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/payroll-periods", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/payroll-periods")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_payslips(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/payslips."""
    resp_coherent = client.get("/api/v1/hr/payslips", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/payslips", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/payslips")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_reports_attendance_summary(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/reports/attendance-summary."""
    resp_coherent = client.get("/api/v1/hr/reports/attendance-summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/reports/attendance-summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/reports/attendance-summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_skill_matrix(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/skill-matrix."""
    resp_coherent = client.get("/api/v1/hr/skill-matrix", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/skill-matrix", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/skill-matrix")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_skills(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/skills."""
    resp_coherent = client.get("/api/v1/hr/skills", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/skills", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/skills")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_hr_training_records(client, auth_headers):
    """Cross-tenant isolation for /api/v1/hr/training-records."""
    resp_coherent = client.get("/api/v1/hr/training-records", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/hr/training-records", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/hr/training-records")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi."""
    resp_coherent = client.get("/api/v1/indirizzi", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi_cerca(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi/cerca."""
    resp_coherent = client.get("/api/v1/indirizzi/cerca", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi/cerca", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi/cerca")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi_comuni(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi/comuni."""
    resp_coherent = client.get("/api/v1/indirizzi/comuni", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi/comuni", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi/comuni")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi_geocodifica(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi/geocodifica."""
    resp_coherent = client.get("/api/v1/indirizzi/geocodifica", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi/geocodifica", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi/geocodifica")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi_geocodifica_inversa(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi/geocodifica-inversa."""
    resp_coherent = client.get("/api/v1/indirizzi/geocodifica-inversa", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi/geocodifica-inversa", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi/geocodifica-inversa")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi_province(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi/province."""
    resp_coherent = client.get("/api/v1/indirizzi/province", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi/province", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi/province")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_indirizzi_regioni(client, auth_headers):
    """Cross-tenant isolation for /api/v1/indirizzi/regioni."""
    resp_coherent = client.get("/api/v1/indirizzi/regioni", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/indirizzi/regioni", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/indirizzi/regioni")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_inventory_counts(client, auth_headers):
    """Cross-tenant isolation for /api/v1/inventory/counts."""
    resp_coherent = client.get("/api/v1/inventory/counts", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/inventory/counts", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/inventory/counts")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_inventory_locations(client, auth_headers):
    """Cross-tenant isolation for /api/v1/inventory/locations."""
    resp_coherent = client.get("/api/v1/inventory/locations", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/inventory/locations", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/inventory/locations")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_inventory_movements(client, auth_headers):
    """Cross-tenant isolation for /api/v1/inventory/movements."""
    resp_coherent = client.get("/api/v1/inventory/movements", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/inventory/movements", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/inventory/movements")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_inventory_reports_low_stock(client, auth_headers):
    """Cross-tenant isolation for /api/v1/inventory/reports/low-stock."""
    resp_coherent = client.get("/api/v1/inventory/reports/low-stock", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/inventory/reports/low-stock", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/inventory/reports/low-stock")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_inventory_reports_stock_summary(client, auth_headers):
    """Cross-tenant isolation for /api/v1/inventory/reports/stock-summary."""
    resp_coherent = client.get("/api/v1/inventory/reports/stock-summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/inventory/reports/stock-summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/inventory/reports/stock-summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_inventory_stock(client, auth_headers):
    """Cross-tenant isolation for /api/v1/inventory/stock."""
    resp_coherent = client.get("/api/v1/inventory/stock", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/inventory/stock", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/inventory/stock")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_invoicing_invoices(client, auth_headers):
    """Cross-tenant isolation for /api/v1/invoicing/invoices."""
    resp_coherent = client.get("/api/v1/invoicing/invoices", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/invoicing/invoices", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/invoicing/invoices")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_logistics_geocode(client, auth_headers):
    """Cross-tenant isolation for /api/v1/logistics/geocode."""
    resp_coherent = client.get("/api/v1/logistics/geocode", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/logistics/geocode", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/logistics/geocode")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_lots(client, auth_headers):
    """Cross-tenant isolation for /api/v1/lots."""
    resp_coherent = client.get("/api/v1/lots", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/lots", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/lots")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_manufacturing_bom(client, auth_headers):
    """Cross-tenant isolation for /api/v1/manufacturing/bom."""
    resp_coherent = client.get("/api/v1/manufacturing/bom", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/manufacturing/bom", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/manufacturing/bom")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_manufacturing_production_orders(client, auth_headers):
    """Cross-tenant isolation for /api/v1/manufacturing/production-orders."""
    resp_coherent = client.get("/api/v1/manufacturing/production-orders", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/manufacturing/production-orders", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/manufacturing/production-orders")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_manufacturing_work_cycles(client, auth_headers):
    """Cross-tenant isolation for /api/v1/manufacturing/work-cycles."""
    resp_coherent = client.get("/api/v1/manufacturing/work-cycles", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/manufacturing/work-cycles", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/manufacturing/work-cycles")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_marketplace_blocks(client, auth_headers):
    """Cross-tenant isolation for /api/v1/marketplace/blocks."""
    resp_coherent = client.get("/api/v1/marketplace/blocks", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/marketplace/blocks", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/marketplace/blocks")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_marketplace_builder_archetypes(client, auth_headers):
    """Cross-tenant isolation for /api/v1/marketplace/builder/archetypes."""
    resp_coherent = client.get("/api/v1/marketplace/builder/archetypes", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/marketplace/builder/archetypes", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/marketplace/builder/archetypes")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_marketplace_categories(client, auth_headers):
    """Cross-tenant isolation for /api/v1/marketplace/categories."""
    resp_coherent = client.get("/api/v1/marketplace/categories", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/marketplace/categories", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/marketplace/categories")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_marketplace_my_listings(client, auth_headers):
    """Cross-tenant isolation for /api/v1/marketplace/my-listings."""
    resp_coherent = client.get("/api/v1/marketplace/my-listings", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/marketplace/my-listings", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/marketplace/my-listings")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_marketplace_payments(client, auth_headers):
    """Cross-tenant isolation for /api/v1/marketplace/payments."""
    resp_coherent = client.get("/api/v1/marketplace/payments", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/marketplace/payments", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/marketplace/payments")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_maturities(client, auth_headers):
    """Cross-tenant isolation for /api/v1/maturities."""
    resp_coherent = client.get("/api/v1/maturities", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/maturities", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/maturities")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_maturities_summary(client, auth_headers):
    """Cross-tenant isolation for /api/v1/maturities/summary."""
    resp_coherent = client.get("/api/v1/maturities/summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/maturities/summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/maturities/summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_modules(client, auth_headers):
    """Cross-tenant isolation for /api/v1/modules/."""
    resp_coherent = client.get("/api/v1/modules/", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/modules/", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/modules/")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_modules_categories(client, auth_headers):
    """Cross-tenant isolation for /api/v1/modules/categories."""
    resp_coherent = client.get("/api/v1/modules/categories", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/modules/categories", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/modules/categories")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_modules_enabled(client, auth_headers):
    """Cross-tenant isolation for /api/v1/modules/enabled."""
    resp_coherent = client.get("/api/v1/modules/enabled", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/modules/enabled", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/modules/enabled")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_movement_reasons(client, auth_headers):
    """Cross-tenant isolation for /api/v1/movement-reasons."""
    resp_coherent = client.get("/api/v1/movement-reasons", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/movement-reasons", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/movement-reasons")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_mrp_runs(client, auth_headers):
    """Cross-tenant isolation for /api/v1/mrp/runs."""
    resp_coherent = client.get("/api/v1/mrp/runs", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/mrp/runs", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/mrp/runs")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_nazioni(client, auth_headers):
    """Cross-tenant isolation for /api/v1/nazioni."""
    resp_coherent = client.get("/api/v1/nazioni", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/nazioni", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/nazioni")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_price_lists(client, auth_headers):
    """Cross-tenant isolation for /api/v1/price-lists."""
    resp_coherent = client.get("/api/v1/price-lists", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/price-lists", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/price-lists")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_product_categories(client, auth_headers):
    """Cross-tenant isolation for /api/v1/product-categories."""
    resp_coherent = client.get("/api/v1/product-categories", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/product-categories", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/product-categories")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_products(client, auth_headers):
    """Cross-tenant isolation for /api/v1/products."""
    resp_coherent = client.get("/api/v1/products", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/products", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/products")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_project_management_projects(client, auth_headers):
    """Cross-tenant isolation for /api/v1/project-management/projects."""
    resp_coherent = client.get("/api/v1/project-management/projects", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/project-management/projects", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/project-management/projects")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_project_management_summary(client, auth_headers):
    """Cross-tenant isolation for /api/v1/project-management/summary."""
    resp_coherent = client.get("/api/v1/project-management/summary", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/project-management/summary", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/project-management/summary")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_project_management_timesheets(client, auth_headers):
    """Cross-tenant isolation for /api/v1/project-management/timesheets."""
    resp_coherent = client.get("/api/v1/project-management/timesheets", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/project-management/timesheets", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/project-management/timesheets")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_projects(client, auth_headers):
    """Cross-tenant isolation for /api/v1/projects."""
    resp_coherent = client.get("/api/v1/projects", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/projects", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/projects")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_province(client, auth_headers):
    """Cross-tenant isolation for /api/v1/province."""
    resp_coherent = client.get("/api/v1/province", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/province", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/province")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_purchase_requests(client, auth_headers):
    """Cross-tenant isolation for /api/v1/purchase-requests."""
    resp_coherent = client.get("/api/v1/purchase-requests", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/purchase-requests", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/purchase-requests")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_purchase_returns(client, auth_headers):
    """Cross-tenant isolation for /api/v1/purchase-returns."""
    resp_coherent = client.get("/api/v1/purchase-returns", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/purchase-returns", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/purchase-returns")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_purchases(client, auth_headers):
    """Cross-tenant isolation for /api/v1/purchases."""
    resp_coherent = client.get("/api/v1/purchases", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/purchases", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/purchases")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_regioni(client, auth_headers):
    """Cross-tenant isolation for /api/v1/regioni."""
    resp_coherent = client.get("/api/v1/regioni", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/regioni", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/regioni")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_relationship_manager_graph(client, auth_headers):
    """Cross-tenant isolation for /api/v1/relationship-manager/graph."""
    resp_coherent = client.get("/api/v1/relationship-manager/graph", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/relationship-manager/graph", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/relationship-manager/graph")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_relationship_manager_models(client, auth_headers):
    """Cross-tenant isolation for /api/v1/relationship-manager/models."""
    resp_coherent = client.get("/api/v1/relationship-manager/models", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/relationship-manager/models", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/relationship-manager/models")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_relationship_manager_relationshi(client, auth_headers):
    """Cross-tenant isolation for /api/v1/relationship-manager/relationships."""
    resp_coherent = client.get("/api/v1/relationship-manager/relationships", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/relationship-manager/relationships", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/relationship-manager/relationships")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_report_designer_reports(client, auth_headers):
    """Cross-tenant isolation for /api/v1/report-designer/reports."""
    resp_coherent = client.get("/api/v1/report-designer/reports", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/report-designer/reports", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/report-designer/reports")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_report_designer_sources(client, auth_headers):
    """Cross-tenant isolation for /api/v1/report-designer/sources."""
    resp_coherent = client.get("/api/v1/report-designer/sources", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/report-designer/sources", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/report-designer/sources")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_rfqs(client, auth_headers):
    """Cross-tenant isolation for /api/v1/rfqs."""
    resp_coherent = client.get("/api/v1/rfqs", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/rfqs", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/rfqs")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_riba_batches(client, auth_headers):
    """Cross-tenant isolation for /api/v1/riba/batches."""
    resp_coherent = client.get("/api/v1/riba/batches", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/riba/batches", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/riba/batches")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_ruoli(client, auth_headers):
    """Cross-tenant isolation for /api/v1/ruoli."""
    resp_coherent = client.get("/api/v1/ruoli", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/ruoli", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/ruoli")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_sales_orders(client, auth_headers):
    """Cross-tenant isolation for /api/v1/sales/orders."""
    resp_coherent = client.get("/api/v1/sales/orders", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/sales/orders", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/sales/orders")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_serial_numbers(client, auth_headers):
    """Cross-tenant isolation for /api/v1/serial-numbers."""
    resp_coherent = client.get("/api/v1/serial-numbers", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/serial-numbers", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/serial-numbers")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_soggetti(client, auth_headers):
    """Cross-tenant isolation for /api/v1/soggetti."""
    resp_coherent = client.get("/api/v1/soggetti", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/soggetti", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/soggetti")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_sys_actions(client, auth_headers):
    """Cross-tenant isolation for /api/v1/sys-actions."""
    resp_coherent = client.get("/api/v1/sys-actions", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/sys-actions", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/sys-actions")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_sys_components(client, auth_headers):
    """Cross-tenant isolation for /api/v1/sys-components."""
    resp_coherent = client.get("/api/v1/sys-components", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/sys-components", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/sys-components")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_sys_models(client, auth_headers):
    """Cross-tenant isolation for /api/v1/sys-models."""
    resp_coherent = client.get("/api/v1/sys-models", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/sys-models", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/sys-models")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_sys_views(client, auth_headers):
    """Cross-tenant isolation for /api/v1/sys-views."""
    resp_coherent = client.get("/api/v1/sys-views", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/sys-views", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/sys-views")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_system_modules_info(client, auth_headers):
    """Cross-tenant isolation for /api/v1/system/modules-info."""
    resp_coherent = client.get("/api/v1/system/modules-info", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/system/modules-info", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/system/modules-info")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_system_search(client, auth_headers):
    """Cross-tenant isolation for /api/v1/system/search."""
    resp_coherent = client.get("/api/v1/system/search", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/system/search", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/system/search")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_tax_rates(client, auth_headers):
    """Cross-tenant isolation for /api/v1/tax-rates."""
    resp_coherent = client.get("/api/v1/tax-rates", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/tax-rates", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/tax-rates")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_templates_templates(client, auth_headers):
    """Cross-tenant isolation for /api/v1/templates/templates."""
    resp_coherent = client.get("/api/v1/templates/templates", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/templates/templates", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/templates/templates")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_tenant(client, auth_headers):
    """Cross-tenant isolation for /api/v1/tenant/."""
    resp_coherent = client.get("/api/v1/tenant/", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/tenant/", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/tenant/")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_tenant_users(client, auth_headers):
    """Cross-tenant isolation for /api/v1/tenant/users."""
    resp_coherent = client.get("/api/v1/tenant/users", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/tenant/users", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/tenant/users")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_tests_executions(client, auth_headers):
    """Cross-tenant isolation for /api/v1/tests/executions."""
    resp_coherent = client.get("/api/v1/tests/executions", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/tests/executions", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/tests/executions")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_tests_modules_status(client, auth_headers):
    """Cross-tenant isolation for /api/v1/tests/modules/status."""
    resp_coherent = client.get("/api/v1/tests/modules/status", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/tests/modules/status", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/tests/modules/status")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_tests_suites(client, auth_headers):
    """Cross-tenant isolation for /api/v1/tests/suites."""
    resp_coherent = client.get("/api/v1/tests/suites", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/tests/suites", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/tests/suites")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_units_of_measure(client, auth_headers):
    """Cross-tenant isolation for /api/v1/units-of-measure."""
    resp_coherent = client.get("/api/v1/units-of-measure", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/units-of-measure", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/units-of-measure")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_users(client, auth_headers):
    """Cross-tenant isolation for /api/v1/users/."""
    resp_coherent = client.get("/api/v1/users/", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/users/", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/users/")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_users_permissions(client, auth_headers):
    """Cross-tenant isolation for /api/v1/users/permissions."""
    resp_coherent = client.get("/api/v1/users/permissions", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/users/permissions", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/users/permissions")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_vat_intrastat(client, auth_headers):
    """Cross-tenant isolation for /api/v1/vat/intrastat."""
    resp_coherent = client.get("/api/v1/vat/intrastat", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/vat/intrastat", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/vat/intrastat")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_vat_liquidations(client, auth_headers):
    """Cross-tenant isolation for /api/v1/vat/liquidations."""
    resp_coherent = client.get("/api/v1/vat/liquidations", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/vat/liquidations", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/vat/liquidations")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_vat_register(client, auth_headers):
    """Cross-tenant isolation for /api/v1/vat/register."""
    resp_coherent = client.get("/api/v1/vat/register", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/vat/register", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/vat/register")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_vie(client, auth_headers):
    """Cross-tenant isolation for /api/v1/vie/."""
    resp_coherent = client.get("/api/v1/vie/", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/vie/", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/vie/")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_webhooks(client, auth_headers):
    """Cross-tenant isolation for /api/v1/webhooks."""
    resp_coherent = client.get("/api/v1/webhooks", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/webhooks", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/webhooks")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_webhooks_deliveries(client, auth_headers):
    """Cross-tenant isolation for /api/v1/webhooks/deliveries."""
    resp_coherent = client.get("/api/v1/webhooks/deliveries", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/webhooks/deliveries", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/webhooks/deliveries")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_webhooks_events(client, auth_headers):
    """Cross-tenant isolation for /api/v1/webhooks/events."""
    resp_coherent = client.get("/api/v1/webhooks/events", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/webhooks/events", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/webhooks/events")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_wizard_sessions(client, auth_headers):
    """Cross-tenant isolation for /api/v1/wizard/sessions."""
    resp_coherent = client.get("/api/v1/wizard/sessions", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/wizard/sessions", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/wizard/sessions")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_workflows(client, auth_headers):
    """Cross-tenant isolation for /api/v1/workflows."""
    resp_coherent = client.get("/api/v1/workflows", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/workflows", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/workflows")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_workflows_canvas(client, auth_headers):
    """Cross-tenant isolation for /api/v1/workflows/canvas."""
    resp_coherent = client.get("/api/v1/workflows/canvas", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/workflows/canvas", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/workflows/canvas")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_workflows_step_types(client, auth_headers):
    """Cross-tenant isolation for /api/v1/workflows/step-types."""
    resp_coherent = client.get("/api/v1/workflows/step-types", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/workflows/step-types", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/workflows/step-types")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__api_v1_workflows_triggers(client, auth_headers):
    """Cross-tenant isolation for /api/v1/workflows/triggers."""
    resp_coherent = client.get("/api/v1/workflows/triggers", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/api/v1/workflows/triggers", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/api/v1/workflows/triggers")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__openapi_json(client, auth_headers):
    """Cross-tenant isolation for /openapi.json."""
    resp_coherent = client.get("/openapi.json", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/openapi.json", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/openapi.json")
    assert resp_no_tenant.status_code in (200, 401, 403)

def test_cross_tenant__swagger_ui(client, auth_headers):
    """Cross-tenant isolation for /swagger-ui."""
    resp_coherent = client.get("/swagger-ui", headers=auth_headers)
    assert resp_coherent.status_code == 200
    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})
    resp_incoh = client.get("/swagger-ui", headers=headers_incoh)
    assert resp_incoh.status_code != 500
    resp_no_tenant = client.get("/swagger-ui")
    assert resp_no_tenant.status_code in (200, 401, 403)