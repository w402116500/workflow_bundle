package com.example.dormitory;

public class AccommodationOrderController {
    public String submitAccommodation(Long roomId) {
        return "submit";
    }

    public String approveAccommodation(Long orderId) {
        return "approve";
    }

    public String queryAccommodation(Long orderId) {
        return "query";
    }
}
