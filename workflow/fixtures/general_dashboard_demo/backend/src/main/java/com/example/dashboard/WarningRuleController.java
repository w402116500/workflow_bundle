package com.example.dashboard;

public class WarningRuleController {
    public String saveRule(Long metricId) {
        return "save-rule";
    }

    public String processWarning(Long ruleId) {
        return "process-warning";
    }
}
