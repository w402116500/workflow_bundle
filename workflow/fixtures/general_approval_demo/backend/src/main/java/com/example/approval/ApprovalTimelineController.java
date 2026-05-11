package com.example.approval;

public class ApprovalTimelineController {
    public String queryTimeline(Long orderId) {
        return "timeline";
    }

    public String queryFeedback(Long orderId) {
        return "feedback";
    }
}
