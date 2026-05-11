package com.example.dashboard;

public class ReportExportController {
    public String exportReport(Long widgetId) {
        return "export";
    }

    public String queryDashboard(Long widgetId) {
        return "query";
    }
}
