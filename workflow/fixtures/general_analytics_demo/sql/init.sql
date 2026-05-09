CREATE TABLE analytics_user (
    id BIGINT PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);

CREATE TABLE indicator_definition (
    id BIGINT PRIMARY KEY,
    indicator_name VARCHAR(128) NOT NULL,
    warning_threshold DECIMAL(12, 2)
);

CREATE TABLE dashboard_card (
    id BIGINT PRIMARY KEY,
    indicator_id BIGINT NOT NULL,
    card_title VARCHAR(128) NOT NULL,
    publish_status VARCHAR(32) NOT NULL
);

CREATE TABLE warning_record (
    id BIGINT PRIMARY KEY,
    indicator_id BIGINT NOT NULL,
    warning_level VARCHAR(32) NOT NULL,
    handling_status VARCHAR(32) NOT NULL
);

CREATE TABLE report_export (
    id BIGINT PRIMARY KEY,
    dashboard_id BIGINT NOT NULL,
    export_status VARCHAR(32) NOT NULL
);
