CREATE TABLE IF NOT EXISTS dormitory_room (
    room_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    building_name VARCHAR(128) NOT NULL,
    room_no VARCHAR(32) NOT NULL,
    room_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS accommodation_order (
    order_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    room_id BIGINT NOT NULL,
    requester_role VARCHAR(32) NOT NULL,
    order_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS repair_work_order (
    work_order_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    room_id BIGINT NOT NULL,
    repair_category VARCHAR(64) NOT NULL,
    work_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS dormitory_feedback_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    related_order_id BIGINT NOT NULL,
    feedback_type VARCHAR(32) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);
