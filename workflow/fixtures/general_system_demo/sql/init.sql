CREATE TABLE IF NOT EXISTS asset_info (
    asset_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    asset_name VARCHAR(128) NOT NULL,
    owner_role VARCHAR(32) NOT NULL,
    status VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS asset_audit_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    asset_id BIGINT NOT NULL,
    operation_type VARCHAR(32) NOT NULL,
    operator_role VARCHAR(32) NOT NULL
);
