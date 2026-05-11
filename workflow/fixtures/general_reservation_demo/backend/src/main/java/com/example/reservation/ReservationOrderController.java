package com.example.reservation;

public class ReservationOrderController {
    public String submitReservation(Long venueId) {
        return "submit";
    }

    public String approveReservation(Long orderId) {
        return "approve";
    }

    public String cancelReservation(Long orderId) {
        return "cancel";
    }

    public String queryReservation(Long orderId) {
        return "query";
    }
}
