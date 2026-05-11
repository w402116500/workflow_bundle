CREATE TABLE approval_user (
    id BIGINT PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    operator_role VARCHAR(32) NOT NULL,
    department_id BIGINT
);

CREATE TABLE approval_template (
    id BIGINT PRIMARY KEY,
    template_name VARCHAR(128) NOT NULL,
    escalation_rule VARCHAR(128)
);

CREATE TABLE application_record (
    id BIGINT PRIMARY KEY,
    applicant_id BIGINT NOT NULL,
    template_id BIGINT NOT NULL,
    application_status VARCHAR(32) NOT NULL
);

CREATE TABLE approval_task (
    id BIGINT PRIMARY KEY,
    application_id BIGINT NOT NULL,
    handler_id BIGINT NOT NULL,
    node_status VARCHAR(32) NOT NULL
);

CREATE TABLE countersign_record (
    id BIGINT PRIMARY KEY,
    application_id BIGINT NOT NULL,
    countersigner_id BIGINT NOT NULL,
    countersign_status VARCHAR(32) NOT NULL
);
