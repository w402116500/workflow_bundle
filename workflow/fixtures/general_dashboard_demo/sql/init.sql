CREATE TABLE IF NOT EXISTS metric_definition (
    metric_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    metric_name VARCHAR(128) NOT NULL,
    metric_type VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS dashboard_widget (
    widget_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    metric_id BIGINT NOT NULL,
    widget_name VARCHAR(128) NOT NULL,
    publish_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS warning_rule (
    rule_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    metric_id BIGINT NOT NULL,
    threshold_value VARCHAR(64) NOT NULL,
    rule_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS export_feedback_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    widget_id BIGINT NOT NULL,
    feedback_type VARCHAR(32) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);
