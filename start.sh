#!/bin/bash
# Taiwan Robotics Meetup 2026 Apr — 抽獎程式啟動腳本
# Usage: ./start.sh [attendees.csv]
cd "$(dirname "$0")"

# Kill any existing server on port 8080
lsof -ti:8080 | xargs kill -9 2>/dev/null

echo "啟動 HTTP server (port 8080)..."
python3 -m http.server 8080 &
SERVER_PID=$!

sleep 0.8
echo "開啟抽獎頁面..."

# Optional CSV argument — append as query param so raffle.html knows which file to load
if [ -n "$1" ]; then
  CSV_PARAM="?csv=$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$1")"
  echo "使用名單：$1"
else
  CSV_PARAM=""
fi

open "http://localhost:8080/raffle.html${CSV_PARAM}"

echo "Server PID: $SERVER_PID"
echo "按 Ctrl+C 結束 server"

# Keep script running; kill server on exit
trap "kill $SERVER_PID 2>/dev/null; echo '已關閉 server'" EXIT
wait $SERVER_PID
