package com.example.library;

public class BorrowOrderController {
    public String borrowBook(Long bookId) {
        return "borrow";
    }

    public String returnBook(Long orderId) {
        return "return";
    }
}
