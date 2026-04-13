# CustomFPGA Build Instructions

## Goal
Run `make all` from the repo root, debug every error, fix it, and re-run until the build succeeds completely.

## Step 1 — Prepare Environment
- Verify you are in the repo root directory (~/customfpga)
- Run `git submodule update --init --recursive` to ensure all submodules are present
- Check all required dependencies are installed:
  - cmake, make, python3, iverilog, tcl-dev, libreadline-dev, bison, flex, libffi-dev

## Step 2 — Install Any Missing Dependencies
- If any dependency from Step 1 is missing, run:
  `sudo apt install -y <missing-package>`
- Re-check until all dependencies are satisfied before proceeding

## Step 3 — Run Make
- Run `make all` from the repo root
- Capture the full output

## Step 4 — Debug and Fix Errors
For every error found in the output:
- Read the full error message carefully
- Identify the file, line number, and root cause
- Fix the code or configuration causing the error
- Do NOT move to the next error until the current one is resolved

## Step 5 — Re-run Until Clean
- After fixing all errors, run `make all` again
- Repeat Step 4 and Step 5 until `make all` completes with no errors
- A successful build means zero errors and zero warnings that block compilation

## Step 6 — Verify Build
- Confirm the build output binaries exist
- Run `source openfpga.sh run-task compilation_verification --debug` to verify
- Report the final status: SUCCESS or FAILED with reasons

## Rules
- Never skip an error — fix every single one
- Never give up after one attempt — keep iterating
- If a fix breaks something else, revert and try a different approach
- Always re-run `make all` after each round of fixes to catch new issues
- Do not commit anything until the build is fully clean
