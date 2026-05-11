package com.example.dormitory;

public class RepairWorkOrderController {
    public String submitRepair(Long roomId) {
        return "submit-repair";
    }

    public String dispatchRepair(Long workOrderId) {
        return "dispatch-repair";
    }

    public String completeRepair(Long workOrderId) {
        return "complete-repair";
    }
}
