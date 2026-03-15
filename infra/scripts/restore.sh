#!/bin/bash
# ============================================
# Abandon PostgreSQL 数据库恢复脚本
# Database Restore Script
# ============================================

set -e

# 配置变量
CONTAINER_NAME="${POSTGRES_CONTAINER:-abandon-postgres}"
DB_NAME="${POSTGRES_DB:-abandon}"
DB_USER="${POSTGRES_USER:-abandon}"
BACKUP_DIR="${BACKUP_DIR:-/opt/abandon/backups}"

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

error() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1" >&2
    exit 1
}

# 显示用法
usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -f, --file FILE   Backup file to restore (required)"
    echo "  -l, --list        List available backups"
    echo "  -h, --help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 -l                           # List available backups"
    echo "  $0 -f abandon_20240101_120000.sql.gz  # Restore specific backup"
    exit 0
}

# 列出可用备份
list_backups() {
    log "Available backups in ${BACKUP_DIR}:"
    if [ -d "${BACKUP_DIR}" ]; then
        ls -lht "${BACKUP_DIR}"/abandon_*.sql.gz 2>/dev/null || log "No backups found"
    else
        log "Backup directory does not exist: ${BACKUP_DIR}"
    fi
}

# 解析参数
BACKUP_FILE=""
LIST_MODE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -f|--file)
            BACKUP_FILE="$2"
            shift 2
            ;;
        -l|--list)
            LIST_MODE=true
            shift
            ;;
        -h|--help)
            usage
            ;;
        *)
            error "Unknown option: $1"
            ;;
    esac
done

# 列表模式
if [ "${LIST_MODE}" = true ]; then
    list_backups
    exit 0
fi

# 验证参数
if [ -z "${BACKUP_FILE}" ]; then
    error "Backup file is required. Use -f option or -l to list available backups."
fi

# 检查备份文件
if [ ! -f "${BACKUP_FILE}" ]; then
    # 尝试在备份目录中查找
    if [ -f "${BACKUP_DIR}/${BACKUP_FILE}" ]; then
        BACKUP_FILE="${BACKUP_DIR}/${BACKUP_FILE}"
    else
        error "Backup file not found: ${BACKUP_FILE}"
    fi
fi

log "Starting restore from: ${BACKUP_FILE}"

# 检查容器是否运行
if ! docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    error "PostgreSQL container '${CONTAINER_NAME}' is not running"
fi

# 确认恢复操作
read -p "This will overwrite the current database. Continue? (yes/no): " confirm
if [ "${confirm}" != "yes" ]; then
    log "Restore cancelled"
    exit 0
fi

# 终止现有连接
log "Terminating existing database connections..."
docker exec "${CONTAINER_NAME}" psql -U "${DB_USER}" -d postgres -c \
    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '${DB_NAME}' AND pid <> pg_backend_pid();" || true

# 恢复数据库
log "Restoring database..."
zcat "${BACKUP_FILE}" | docker exec -i "${CONTAINER_NAME}" psql -U "${DB_USER}" -d "${DB_NAME}"

# 验证恢复
log "Verifying restore..."
TABLE_COUNT=$(docker exec "${CONTAINER_NAME}" psql -U "${DB_USER}" -d "${DB_NAME}" -t -c \
    "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';")
log "Database restored successfully. Tables count: ${TABLE_COUNT}"

log "Restore completed successfully"