CREATE TABLE service_user (
    id BIGINT PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);

CREATE TABLE service_category (
    id BIGINT PRIMARY KEY,
    category_name VARCHAR(128) NOT NULL,
    enabled_flag TINYINT NOT NULL
);

CREATE TABLE service_request (
    id BIGINT PRIMARY KEY,
    citizen_id BIGINT NOT NULL,
    category_id BIGINT NOT NULL,
    request_status VARCHAR(32) NOT NULL
);

CREATE TABLE assignment_record (
    id BIGINT PRIMARY KEY,
    request_id BIGINT NOT NULL,
    operator_id BIGINT NOT NULL,
    assignment_status VARCHAR(32) NOT NULL
);

CREATE TABLE evaluation_record (
    id BIGINT PRIMARY KEY,
    request_id BIGINT NOT NULL,
    score INT NOT NULL,
    feedback_text VARCHAR(255)
);
