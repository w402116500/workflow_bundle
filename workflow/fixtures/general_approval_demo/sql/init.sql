CREATE TABLE IF NOT EXISTS workflow_template (
    template_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    template_name VARCHAR(128) NOT NULL,
    publish_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS approval_order (
    order_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    template_id BIGINT NOT NULL,
    applicant_role VARCHAR(32) NOT NULL,
    order_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS approval_node_record (
    node_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    order_id BIGINT NOT NULL,
    node_name VARCHAR(128) NOT NULL,
    node_status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS approval_feedback_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    order_id BIGINT NOT NULL,
    feedback_type VARCHAR(32) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);
