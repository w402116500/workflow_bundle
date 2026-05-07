CREATE TABLE IF NOT EXISTS venue_info (
    venue_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    venue_name VARCHAR(128) NOT NULL,
    publish_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS reservation_order (
    order_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    venue_id BIGINT NOT NULL,
    requester_role VARCHAR(32) NOT NULL,
    order_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS reservation_audit_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    order_id BIGINT NOT NULL,
    operation_type VARCHAR(32) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);
