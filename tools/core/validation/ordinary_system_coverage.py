from __future__ import annotations

from typing import Any


GENERAL_SYSTEM_MODULE_FAMILIES = ["identity", "service", "content", "query", "security"]
GENERAL_SYSTEM_TEST_TABLE_FAMILIES = [
    "identity-test-table",
    "service-test-table",
    "content-test-table",
    "query-test-table",
    "security-test-table",
    "core-flow-test-table",
    "nonfunctional-test-table",
]
GENERAL_SYSTEM_FIXTURE_COVERAGE = [
    {
        "stage_name": "general_system_fixture",
        "fixture_slug": "general_system_demo",
        "fixture_title": "Workflow Bundle General System Fixture",
        "project_family": "asset-management",
        "coverage_focus": [
            "core CRUD information-system baseline",
            "asset records and ownership state",
            "campus administration style ordinary workflow",
        ],
    },
    {
        "stage_name": "general_library_fixture",
        "fixture_slug": "general_library_demo",
        "fixture_title": "Workflow Bundle General Library Fixture",
        "project_family": "library-management",
        "coverage_focus": [
            "catalog and inventory management",
            "borrow and return service flow",
            "query-driven circulation records",
        ],
    },
    {
        "stage_name": "general_repair_fixture",
        "fixture_slug": "general_repair_demo",
        "fixture_title": "Workflow Bundle General Repair Fixture",
        "project_family": "repair-work-order",
        "coverage_focus": [
            "ticket submission and dispatch",
            "status circulation and processing feedback",
            "service-operation ordinary workflow",
        ],
    },
    {
        "stage_name": "general_reservation_fixture",
        "fixture_slug": "general_reservation_demo",
        "fixture_title": "Workflow Bundle General Reservation Fixture",
        "project_family": "reservation-booking",
        "coverage_focus": [
            "time-slot booking workflow",
            "capacity and availability feedback",
            "reservation-oriented result query",
        ],
    },
    {
        "stage_name": "general_dormitory_fixture",
        "fixture_slug": "general_dormitory_demo",
        "fixture_title": "Workflow Bundle General Dormitory Fixture",
        "project_family": "dormitory-property",
        "coverage_focus": [
            "property and accommodation administration",
            "logistics-style campus operations",
            "resident query and feedback loop",
        ],
    },
    {
        "stage_name": "general_dashboard_fixture",
        "fixture_slug": "general_dashboard_demo",
        "fixture_title": "Workflow Bundle General Dashboard Fixture",
        "project_family": "dashboard-backoffice",
        "coverage_focus": [
            "analytics-first backoffice workflow",
            "dashboard publication and warning rules",
            "report query and export feedback",
        ],
    },
    {
        "stage_name": "general_approval_fixture",
        "fixture_slug": "general_approval_demo",
        "fixture_title": "Workflow Bundle General Approval Fixture",
        "project_family": "approval-workflow",
        "coverage_focus": [
            "template and approval-node maintenance",
            "submit, approve, reject, and resubmit flow",
            "approval-first progress query and result feedback",
        ],
    },
    {
        "stage_name": "general_analytics_fixture",
        "fixture_slug": "general_analytics_demo",
        "fixture_title": "Workflow Bundle General Analytics Fixture",
        "project_family": "analytics-heavy-backoffice",
        "coverage_focus": [
            "analytics-heavy information system beyond dashboard publishing",
            "indicator catalogs, warnings, and report export",
            "decision-support ordinary workflow",
        ],
    },
    {
        "stage_name": "general_cross_approval_fixture",
        "fixture_slug": "general_cross_approval_demo",
        "fixture_title": "Workflow Bundle General Cross Approval Fixture",
        "project_family": "multi-step-cross-department-approval",
        "coverage_focus": [
            "multi-step approval system with role escalation",
            "parallel countersign and cross-department routing",
            "approval progress query and resubmission feedback",
        ],
    },
    {
        "stage_name": "general_public_service_fixture",
        "fixture_slug": "general_public_service_demo",
        "fixture_title": "Workflow Bundle General Public Service Fixture",
        "project_family": "non-campus-public-service",
        "coverage_focus": [
            "non-campus public-service systems with weaker teacher-student role symmetry",
            "citizen, customer-service, and operations roles",
            "service request assignment, handling, and evaluation",
        ],
    },
]


def ordinary_system_coverage_contract_summary() -> dict[str, Any]:
    covered_families = [entry["project_family"] for entry in GENERAL_SYSTEM_FIXTURE_COVERAGE]
    return {
        "validated_fixture_count": len(GENERAL_SYSTEM_FIXTURE_COVERAGE),
        "covered_project_families": covered_families,
        "stable_module_families": list(GENERAL_SYSTEM_MODULE_FAMILIES),
        "stable_test_table_contract": list(GENERAL_SYSTEM_TEST_TABLE_FAMILIES),
        "fixture_stages": GENERAL_SYSTEM_FIXTURE_COVERAGE,
        "pending_edge_families": [],
    }
