#!/bin/bash
# 4-1, 4-2, 4-3 의 확인 명령과 보너스를 일반 계정 student 로 한 번에 실행한다.
# 컨테이너 안에서:  bash verify.sh        (sudo 비밀번호를 한 번 입력)
# 결과는 ~/결과-4-1.txt, 결과-4-2.txt, 결과-4-3.txt 에 저장된다.
if [ "$(whoami)" != "student" ]; then echo "student 계정으로 실행해 주세요."; exit 1; fi
sudo -v || { echo "sudo 비밀번호 확인에 실패했습니다."; exit 1; }
H=/home/agent-admin/agent-app
U=$H/upload_files
r() { printf '$ %s\n' "$1"; eval "$1"; }
title() { printf '\n### %s\n' "$1"; }

part41() {
    cd /srv/practice || return
    echo "실행: $(date '+%F %T') / 계정 $(whoami) / 컨테이너 $(hostname)"
    title "2. 사용자와 그룹"
    r "whoami"; r "id devuser"; r "id guestuser"; r "sudo -u devuser whoami"
    title "5. 공유 디렉터리"
    r "sudo chgrp devteam /srv/practice/shared"; r "chmod 770 /srv/practice/shared"; r "ls -ld /srv/practice/shared"
    r "sudo -u devuser touch /srv/practice/shared/memo.txt"
    r "sudo -u devuser bash -c \"echo 'team memo' > /srv/practice/shared/memo.txt\""
    r "sudo -u devuser cat /srv/practice/shared/memo.txt"
    r "sudo -u devuser ls -l /srv/practice/shared"
    r "sudo -u guestuser ls /srv/practice/shared"
    r "sudo -u guestuser touch /srv/practice/shared/memo2.txt"
    r "sudo -u guestuser id"
    title "거부 1. 읽기"
    r "echo secret > note.txt"; r "chmod u-r note.txt"; r "cat note.txt"; r "ls -l note.txt"; r "chmod u+r note.txt"; r "cat note.txt"
    title "거부 2. 실행"
    r "chmod 644 run.sh"; r './run.sh; echo $?'; r "ls -l run.sh"; r "chmod u+x run.sh"; r './run.sh; echo $?'
    title "거부 3. 디렉터리 진입"
    r "mkdir -p box"; r "chmod u-x box"; r "cd box"; r "ls -ld box"; r "chmod u+x box"; r "cd box && pwd"; cd /srv/practice
    title "6. 프로세스 실행 계정"
    r "sleep 300 > /dev/null 2>&1 &"; r "sudo sh -c 'sleep 300 > /dev/null 2>&1 &'"; sleep 1
    r "ps -eo user:20,pid,args | grep '[s]leep 300'"
    ROOT_PID=$(pgrep -u root -x -f "sleep 300" | head -n 1); MY_PID=$(pgrep -u student -x -f "sleep 300" | head -n 1)
    r "kill $ROOT_PID"; r "ps -o user:20,pid,args -p $ROOT_PID"
    r "kill $MY_PID"; r "sudo kill $ROOT_PID"
    title "보너스. 계정별 접근 범위"
    for who in student devuser guestuser; do
        for dir in /srv/practice /srv/practice/shared; do
            echo "-- $who $dir"
            r "sudo -u $who ls $dir > /dev/null && echo '목록 읽기 됨'"
            r "sudo -u $who touch $dir/t_$who && echo '파일 만들기 됨' && sudo -u $who rm $dir/t_$who"
            r "sudo -u $who bash -c 'cd $dir' && echo '진입 됨'"
        done
    done
}

part42() {
    cd "$HOME" || return
    echo "실행: $(date '+%F %T') / 계정 $(whoami) / 컨테이너 $(hostname)"
    title "1. SSH"
    r "grep -nE '^(Port|PermitRootLogin) ' /etc/ssh/sshd_config"
    r "sudo mkdir -p /run/sshd"; r "sudo sshd -t && echo '문법 검사 통과'"
    r "ss -tlnH | grep -q ':20022 ' || sudo /usr/sbin/sshd"; sleep 1
    r "ss -tlnH | grep 20022"; r "sudo sshd -T | grep -E '^(port|permitrootlogin)'"
    title "2. 방화벽"
    r "sudo ufw status verbose"
    title "3. 계정과 그룹"
    r "id agent-admin"; r "id agent-dev"; r "id agent-test"; r "id student"
    r "sudo -u agent-admin sudo -n ufw status"
    title "4. 권한과 접근 제어 목록"
    r "sudo getfacl $U"
    r "sudo -u agent-admin touch $U/from-admin.txt && echo 'agent-admin 쓰기 성공'"
    r "sudo -u agent-dev touch $U/from-dev.txt && echo 'agent-dev 쓰기 성공'"
    r "sudo -u agent-test ls -l $U"
    r "sudo -u agent-test cat $U/from-dev.txt && echo 'agent-test 읽기 성공'"
    r "sudo -u agent-test touch $U/from-test.txt"
    r "sudo -u agent-test cat $H/api_keys/secret.key"
    r "sudo -u agent-test ls /var/log/agent-app"
    r "sudo ls -ld $H $U $H/api_keys /var/log/agent-app"
    title "5. 환경 변수와 키 파일 (값은 출력하지 않는다)"
    r "cat /etc/profile.d/agent-env.sh"
    r "sudo -u agent-admin bash -lc 'env | grep ^AGENT_ | sort'"
    r "sudo ls -l $H/api_keys/secret.key"
    title "7. 실행 중인 앱"
    r "ps -u agent-admin -o pid,ppid,user,cmd"; r "ss -tlnH | grep 15034"
    title "보너스. 되돌렸다가 다시 적용"
    r "sudo ufw delete allow 20022/tcp"; r "sudo ufw delete allow 15034/tcp"
    r "sudo setfacl -x u:agent-test $U"; r "sudo setfacl -d -x u:agent-test $U"
    r "sudo ufw status"; r "sudo getfacl -p $U"
    r "sudo -u agent-test touch $U/bonus-test.txt && echo 'agent-test 쓰기 성공'"
    r "sudo rm -f $U/bonus-test.txt"
    r "sudo ufw allow 20022/tcp"; r "sudo ufw allow 15034/tcp"
    r "sudo setfacl -m u:agent-test:r-x $U"; r "sudo setfacl -d -m u:agent-test:r-x $U"
    r "sudo ufw status"; r "sudo getfacl -p $U"
    r "sudo -u agent-test touch $U/bonus-test.txt"; r "ss -tlnH | grep -E ':(20022|15034) '"
}

part43() {
    cd /tmp || return
    B=$H/bin
    echo "실행: $(date '+%F %T') / 계정 $(whoami) / 컨테이너 $(hostname)"
    title "1. 배치와 권한"
    r "sudo ls -l $B"
    title "2. 정상 상태"
    r "sudo -u agent-admin $B/monitor.sh; echo \"종료 코드 \$?\""
    r "sudo -u agent-test bash -c $B/monitor.sh; echo \"종료 코드 \$?\""
    title "4. 방화벽 비활성 상태"
    r "sudo ufw disable"; r "sudo -u agent-admin $B/monitor.sh; echo \"종료 코드 \$?\""
    r "sudo ufw --force enable"; r "sudo ufw status | head -n 1"
    title "6. 로그 누적"
    r "sudo tail -n 4 /var/log/agent-app/monitor.log"; r "sudo tail -n 6 /var/log/agent-app/monitor-warn.log"
    title "7. cron"
    r "sudo service cron start"; r "sudo crontab -u agent-admin -l"
    r "date '+%H:%M:%S'; sudo wc -l /var/log/agent-app/monitor.log"
    echo "(2분 10초 기다립니다)"; r "sleep 130"
    r "date '+%H:%M:%S'; sudo wc -l /var/log/agent-app/monitor.log"
    title "보너스. 요약 리포트와 보존 정책"
    r "sudo -u agent-admin $B/report.sh"
    T=/tmp/retention-test
    r "sudo -u agent-admin mkdir -p $T/archive"
    r "sudo -u agent-admin bash -c 'cd $T; echo now > monitor.log; echo old > monitor.log.2; echo z > archive/monitor.log.9.old.gz'"
    r "sudo -u agent-admin touch -d '8 days ago' $T/monitor.log.2"
    r "sudo -u agent-admin touch -d '31 days ago' $T/archive/monitor.log.9.old.gz"
    r "sudo -u agent-admin env MONITOR_LOG_DIR=$T $B/log-retention.sh"
    r "sudo ls -l $T $T/archive"
    r "sudo rm -rf $T"
}

for n in 41 42 43; do
    echo; echo "========== 4-${n#4} 실행 중 =========="
    "part$n" 2>&1 | tee "$HOME/결과-4-${n#4}.txt"
done
echo; echo "끝났습니다. 채팅에 '됐어' 라고 해 주세요."
