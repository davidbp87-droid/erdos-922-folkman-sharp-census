#!/bin/sh
# Reproduce results and run adversarial verification.
set -e
cd "$(dirname "$0")"
nice -n 10 python3 code/compute.py
nice -n 10 python3 code/verify.py
echo "RUN PASS"
