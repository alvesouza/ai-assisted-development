#!/bin/sh
# Regression test for the blender (Pragmatic Programmer Ex 41), in the style of the book's Answer 41.
# Usage: sh blender_test.sh [python-executable]
CMD="${1:-python} $(dirname "$0")/blender.py"
failcount=0
expect_okay() {
    if echo "$*" | $CMD >/dev/null 2>&1; then :; else echo "FAILED! $*"; failcount=$((failcount + 1)); fi
}
expect_fail() {
    if echo "$*" | $CMD >/dev/null 2>&1; then echo "FAILED! (Should have failed): $*"; failcount=$((failcount + 1)); fi
}
# The book's eight cases
expect_okay F123456789876543210E   # full range up and down
expect_fail F5                     # skips speeds
expect_fail 1                      # runs empty
expect_fail F10E1                  # runs empty after emptying
expect_fail F1238                  # skips 3 -> 8
expect_okay FE                     # never turned on
expect_fail F1E                    # empties while running
expect_okay F10E                   # stops, then empties
# Added boundary and double-call cases
expect_fail FF                     # fill twice
expect_fail E                      # empty when empty
expect_okay F0                     # speed 0 -> 0 is a change of zero
expect_fail F12345678909           # 9 -> 0 skips
expect_fail Fx                     # unknown directive
if [ $failcount -gt 0 ]; then echo "*** FAILED $failcount TESTS"; exit 1; fi
echo "blender_test: 13 cases passed"
