#!/bin/bash
# 관제 스크립트: 프로세스·포트·방화벽을 점검하고 시스템 사용률을 로그에 남긴다.
# 배치: $AGENT_HOME/bin/monitor.sh  (소유자 agent-dev, 그룹 agent-core, 권한 750)
# 실행: agent-admin 계정 (수동 실행과 cron 모두)

# ---------------------------------------------------------------
# 1. 경로와 값
#    cron은 로그인 셸의 환경 변수를 물려받지 않으므로 여기서 직접 정한다.
# ---------------------------------------------------------------
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
AGENT_HOME="/home/agent-admin/agent-app"
LOG_DIR="${MONITOR_LOG_DIR:-/var/log/agent-app}"   # 변수는 로그 교체를 시험할 때만 바꾼다
LOG_FILE="$LOG_DIR/monitor.log"
WARN_FILE="$LOG_DIR/monitor-warn.log"
PORT="15034"
CPU_LIMIT="20"
MEM_LIMIT="10"
DISK_LIMIT="80"
MAX_BYTES=$((10 * 1024 * 1024))   # 로그 파일 하나의 최대 크기 10MB
MAX_FILES=10                      # 지금 쓰는 파일을 포함해 최대 10개

PID=""
CPU=""
MEM=""
DISK=""

# 경고는 화면과 경고 파일 양쪽에 남긴다.
warn() {
    echo "[WARNING] $1"
    rotate_log "$WARN_FILE"
    printf '[%s] [WARNING] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$1" >> "$WARN_FILE"
}

# 파일이 10MB에 가까우면 번호를 하나씩 밀고 새 파일을 시작한다. 가장 오래된 것은 지워진다.
rotate_log() {
    local file="$1" size i
    [ -f "$file" ] || return 0
    size=$(stat -c %s "$file")
    [ "$size" -ge $((MAX_BYTES - 200)) ] || return 0   # 200바이트는 다음 한 줄이 들어갈 여유
    rm -f "$file.$((MAX_FILES - 1))"
    for ((i = MAX_FILES - 2; i >= 1; i--)); do
        [ -f "$file.$i" ] && mv "$file.$i" "$file.$((i + 1))"
    done
    mv "$file" "$file.1"
}

# ---------------------------------------------------------------
# 2. 점검 함수 (정상 0, 비정상 1)
# ---------------------------------------------------------------
check_process() {
    # 이름이 15자를 넘으므로 -f 로 전체 명령줄을 비교한다. ^ 는 sudo 같은 다른 프로세스를 빼기 위한 것이다.
    PID=$(pgrep -f "^$AGENT_HOME/agent-app-linux-(x86|arm64)" | head -n 1)
    [ -n "$PID" ]
}

check_port() {
    # 리슨 중인 TCP 소켓 목록의 4번째 칸이 주소:포트다.
    ss -tlnH | awk '{print $4}' | grep -q ":$PORT\$"
}

check_firewall() {
    # sudoers 에 허용해 둔 명령이라 암호 없이 실제 상태를 읽을 수 있다.
    sudo -n /usr/sbin/ufw status 2>/dev/null | grep -q '^Status: active'
}

# /proc/stat 첫 줄에서 (전체 시간, 쉰 시간)을 읽는다.
read_cpu() {
    awk '/^cpu /{ total = 0; for (i = 2; i <= 9; i++) total += $i; print total, $5 + $6 }' /proc/stat
}

collect_usage() {
    local total1 idle1 total2 idle2
    # CPU: 1초 간격으로 두 번 읽어, 그 사이에 일한 시간의 비율을 구한다.
    read -r total1 idle1 <<< "$(read_cpu)"
    sleep 1
    read -r total2 idle2 <<< "$(read_cpu)"
    CPU=$(awk -v t=$((total2 - total1)) -v i=$((idle2 - idle1)) 'BEGIN { printf "%.1f", (t > 0) ? (t - i) * 100 / t : 0 }')
    # 메모리: 전체에서 바로 쓸 수 있는 양을 뺀 비율
    MEM=$(awk '/^MemTotal:/{t=$2} /^MemAvailable:/{a=$2} END { printf "%.1f", (t - a) * 100 / t }' /proc/meminfo)
    # 디스크: 루트(/) 파티션 사용률
    DISK=$(df -P / | awk 'NR == 2 { sub("%", "", $5); print $5 }')
}

# 첫째 값이 둘째 값보다 크면 참 (소수점 비교)
over() {
    awk -v a="$1" -v b="$2" 'BEGIN { exit !(a > b) }'
}

# ---------------------------------------------------------------
# 3. 점검: 서비스가 죽었으면 실패(종료), 그 밖의 위험 신호는 경고만
# ---------------------------------------------------------------
echo "====== SYSTEM MONITOR RESULT ======"
echo "[HEALTH CHECK]"

if ! check_process; then
    echo "Checking process ... [FAIL]"
    warn "process not found: agent-app"
    exit 1
fi
echo "Checking process ... [OK] (PID: $PID)"

if ! check_port; then
    echo "Checking port $PORT ... [FAIL]"
    warn "port $PORT is not listening"
    exit 1
fi
echo "Checking port $PORT ... [OK]"

echo "[STATUS CHECK]"
if check_firewall; then
    echo "Checking firewall ... [OK]"
else
    warn "firewall inactive"
fi

echo "[RESOURCE MONITORING]"
collect_usage
echo "CPU Usage : $CPU%"
echo "MEM Usage : $MEM%"
echo "DISK Used : $DISK%"

if over "$CPU" "$CPU_LIMIT"; then
    warn "CPU threshold exceeded ($CPU% > $CPU_LIMIT%)"
fi
if over "$MEM" "$MEM_LIMIT"; then
    warn "MEM threshold exceeded ($MEM% > $MEM_LIMIT%)"
fi
if over "$DISK" "$DISK_LIMIT"; then
    warn "DISK threshold exceeded ($DISK% > $DISK_LIMIT%)"
fi

# ---------------------------------------------------------------
# 4. 로그 한 줄 추가
# ---------------------------------------------------------------
rotate_log "$LOG_FILE"
printf '[%s] PID:%s CPU:%s%% MEM:%s%% DISK_USED:%s%%\n' \
    "$(date '+%Y-%m-%d %H:%M:%S')" "$PID" "$CPU" "$MEM" "$DISK" >> "$LOG_FILE"
echo "[INFO] Log appended: $LOG_FILE"

exit 0
