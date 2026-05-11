package com.example.approval;

public class ApprovalOrderController {
    public String submitOrder(Long templateId) {
        return "submit";
    }

    public String approveOrder(Long orderId) {
        return "approve";
    }

    public String rejectOrder(Long orderId) {
        return "reject";
    }
}
