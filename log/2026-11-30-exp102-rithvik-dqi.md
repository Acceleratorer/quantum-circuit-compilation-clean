# exp-102 run log

- Kaggle kernel: `accelra/exp-102-rithvik-milestone-dqi-source`, version 11.
- Source: `rithvikredrouthu/qcc-milestone-generators`, `dqi/`, Apache-2.0.
- Source-only build; no compiled circuit was used as a build input.
- Published source snapshot lacked two writable build conveniences, so the
  kernel materialized `snap/gapb-simple-middle/syed_complete` from `src/gen/syed`
  and rebuilt `src/kit.zip` from `src/kit` before invoking `build.sh`.
- Both published SHA-256 output checks matched exactly.
- Official verifier: 102,400 shots per output, status PASS.
- Decision: close as no-go for the current Top 1 gate; do not submit.
