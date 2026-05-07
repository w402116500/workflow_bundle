CREATE TABLE IF NOT EXISTS book_catalog (
    book_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    book_name VARCHAR(128) NOT NULL,
    category_name VARCHAR(64) NOT NULL,
    inventory_count INT NOT NULL
);

CREATE TABLE IF NOT EXISTS borrow_order (
    order_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    book_id BIGINT NOT NULL,
    borrower_role VARCHAR(32) NOT NULL,
    order_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS borrow_audit_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    order_id BIGINT NOT NULL,
    operation_type VARCHAR(32) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);
