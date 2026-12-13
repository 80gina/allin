#!/bin/bash
# 관제 로그 요약: CPU, 메모리, 디스크의 평균·최대·최소와 표본 수를 출력한다.
# 사용법: report.sh                                  (전체)
#         report.sh "2026-12-10 15:00:00" "2026-12-10 16:00:00"   (구간)
LOG_DIR="${MONITOR_LOG_DIR:-/var/log/agent-app}"
START="${1:-}"
END="${2:-}"

if [ -n "$START" ] && [ -z "$END" ]; then
    echo "[ERROR] 시작 시각을 주면 종료 시각도 필요합니다." >&2
    exit 2
fi

FILES=()
for f in "$LOG_DIR"/monitor.log "$LOG_DIR"/monitor.log.[0-9]*; do
    [ -r "$f" ] && FILES+=("$f")
done
if [ "${#FILES[@]}" -eq 0 ]; then
    echo "[ERROR] 읽을 수 있는 monitor.log 가 없습니다: $LOG_DIR" >&2
    exit 1
fi

cat "${FILES[@]}" | awk -v start="$START" -v end="$END" '
function value(text,   v) { v = text; sub(/^[A-Z_]+:/, "", v); sub(/%$/, "", v); return v + 0 }
function add(name, v) {
    sum[name] += v
    if (!(name in max) || v > max[name]) max[name] = v
    if (!(name in min) || v < min[name]) min[name] = v
}
/^\[[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] / {
    stamp = substr($0, 2, 19)
    if (start != "" && (stamp < start || stamp > end)) next
    n++
    if (first == "" || stamp < first) first = stamp
    if (stamp > last) last = stamp
    add("CPU", value($4)); add("MEM", value($5)); add("DISK", value($6))
}
END {
    if (n == 0) { print "[ERROR] 해당 구간에 기록이 없습니다." > "/dev/stderr"; exit 1 }
    printf "====== MONITOR REPORT ======\n"
    printf "구간   : %s ~ %s\n", first, last
    printf "표본 수: %d\n", n
    printf "항목      평균     최대     최소\n"
    split("CPU MEM DISK", names, " ")
    for (i = 1; i <= 3; i++) {
        k = names[i]
        printf "%-6s %7.1f%% %7.1f%% %7.1f%%\n", k, sum[k] / n, max[k], min[k]
    }
}'
