# The framework's own terminal client, `adk run`, on the sample. Counter after each run.
cd "$(dirname "$0")"; export STUDY=$PWD CALLS='[["reimburse",{"amount":5000}]]'
r(){ export CASE="run-$1"; rm -f counter-$CASE.txt; echo "== $1"; printf "$2" | .venv/bin/adk run --in_memory agents/study_sample 2>&1 | grep -vE "Warning|warn|^$|Log setup|tail -F" | tail -9 | cut -c1-260; echo "counter=$(cat counter-$CASE.txt 2>/dev/null | wc -l | tr -d ' ')"; }
r yes 'please\nyes\nexit\n'; r no 'please\nno\nexit\n'; r no-dont "please\nno, don't\nexit\n"; r enter 'please\n\nexit\n'; r keyboard-closed 'please\n'
CALLS='[["reimburse",{"amount":5000}],["reimburse",{"amount":9000}]]' r two-yes-then-no 'please\nyes\nno\nexit\n'
