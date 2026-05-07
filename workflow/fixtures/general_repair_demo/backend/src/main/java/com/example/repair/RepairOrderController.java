package com.example.repair;

public class RepairOrderController {
    public String submitRepairOrder(Long categoryId) {
        return "submit";
    }

    public String dispatchRepairOrder(Long orderId) {
        return "dispatch";
    }

    public String queryRepairOrder(Long orderId) {
        return "query";
    }
}
