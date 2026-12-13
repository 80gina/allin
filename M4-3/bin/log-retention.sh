#!/bin/bash
# 로그 보존 정책: 7일이 지난 교체 로그는 압축해 archive/ 로 옮기고, 30일이 지난 압축 파일은 지운다.
# 지금 쓰는 monitor.log 와 monitor-warn.log 는 건드리지 않는다.
LOG_DIR="${MONITOR_LOG_DIR:-/var/log/agent-app}"
ARCHIVE_DIR="$LOG_DIR/archive"
COMPRESS_MIN=$((7 * 24 * 60))
DELETE_MIN=$((30 * 24 * 60))

fail() { echo "[ERROR] $1" >&2; exit 1; }

[ -d "$LOG_DIR" ] || fail "로그 디렉토리가 없습니다: $LOG_DIR"
{ [ -r "$LOG_DIR" ] && [ -w "$LOG_DIR" ] && [ -x "$LOG_DIR" ]; } || fail "로그 디렉토리 권한이 부족합니다: $LOG_DIR"
mkdir -p "$ARCHIVE_DIR" || fail "보관 디렉토리를 만들 수 없습니다: $ARCHIVE_DIR"
[ -w "$ARCHIVE_DIR" ] || fail "보관 디렉토리에 쓸 수 없습니다: $ARCHIVE_DIR"

moved=0
while IFS= read -r -d '' file; do
    target="$ARCHIVE_DIR/$(basename "$file").$(date -r "$file" '+%Y%m%d%H%M%S').gz"
    if gzip -c "$file" > "$target" && touch -r "$file" "$target"; then
        rm -f "$file"
        echo "[INFO] 압축: $(basename "$file") -> archive/$(basename "$target")"
        moved=$((moved + 1))
    else
        rm -f "$target"
        echo "[WARNING] 압축 실패, 원본을 남깁니다: $file" >&2
    fi
done < <(find "$LOG_DIR" -maxdepth 1 -type f \( -name 'monitor.log.[0-9]*' -o -name 'monitor-warn.log.[0-9]*' \) -mmin +"$COMPRESS_MIN" -print0)

deleted=0
while IFS= read -r -d '' file; do
    rm -f "$file" && { echo "[INFO] 삭제: archive/$(basename "$file")"; deleted=$((deleted + 1)); }
done < <(find "$ARCHIVE_DIR" -maxdepth 1 -type f -name '*.gz' -mmin +"$DELETE_MIN" -print0)

echo "[DONE] 압축 $moved개, 삭제 $deleted개"
