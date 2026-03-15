#!/bin/bash
# ============================================
# Abandon PostgreSQL 数据库备份脚本
# Database Backup Script
# ============================================

set -e

# 配置变量
CONTAINER_NAME="${POSTGRES_CONTAINER:-abandon-postgres}"
DB_NAME="${POSTGRES_DB:-abandon}"
DB_USER="${POSTGRES_USER:-abandon}"
BACKUP_DIR="${BACKUP_DIR:-/opt/abandon/backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/abandon_${TIMESTAMP}.sql.gz"

# S3 配置（可选）
S3_BUCKET="${BACKUP_S3_BUCKET:-}"
S3_ENABLED="${S3_ENABLED:-false}"

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

error() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1" >&2
    exit 1
}

# 创建备份目录
mkdir -p "${BACKUP_DIR}"

log "Starting backup for database: ${DB_NAME}"

# 检查容器是否运行
if ! docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    error "PostgreSQL container '${CONTAINER_NAME}' is not running"
fi

# 执行备份
log "Creating database dump..."
docker exec "${CONTAINER_NAME}" pg_dump -U "${DB_USER}" -d "${DB_NAME}" --clean --if-exists | gzip > "${BACKUP_FILE}"

# 检查备份文件
if [ -f "${BACKUP_FILE}" ]; then
    BACKUP_SIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
    log "Backup created successfully: ${BACKUP_FILE} (${BACKUP_SIZE})"
else
    error "Backup file was not created"
fi

# 上传到 S3（如果配置）
if [ "${S3_ENABLED}" = "true" ] && [ -n "${S3_BUCKET}" ]; then
    log "Uploading backup to S3..."
    if aws s3 cp "${BACKUP_FILE}" "s3://${S3_BUCKET}/backups/$(basename ${BACKUP_FILE})"; then
        log "Backup uploaded to S3 successfully"
    else
        log "Warning: Failed to upload backup to S3"
    fi
fi

# 清理旧备份（保留指定天数）
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"
log "Cleaning up backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "abandon_*.sql.gz" -type f -mtime +${RETENTION_DAYS} -delete
log "Cleanup completed"

# 显示当前备份列表
log "Current backups:"
ls -lh "${BACKUP_DIR}"/abandon_*.sql.gz 2>/dev/null || log "No backups found"

log "Backup completed successfully"