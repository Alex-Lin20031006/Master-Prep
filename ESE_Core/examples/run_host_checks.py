"""Run the repository's standalone educational host checks.

Requires Python 3, a C11/C17 compiler and a C++17 compiler. Optional --rtl requires Icarus
Verilog (iverilog, vvp). No network, hardware, credentials or external data
are used. Generated files are written to a temporary directory.
"""
from pathlib import Path
import argparse
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PYTHON_TESTS = (
    "check_models.py",
    "check_practical_models.py",
    "signals/alias_demo.py",
    "signals/filter_comparison.py",
    "signals/feedback_sim.py",
    "signals/math_dsp.py",
    "advanced/expression_parser.py",
    "advanced/bounded_queue_model.py",
    "advanced/finite_ring_check.py",
)
C_TESTS = (
    "host_stats_lab.c",
    "firmware_core.c",
    "signals/moving_mean.c",
    "signals/fixed_point.c",
)

def run(command, cwd, env=None):
    print("+", shlex.join(str(x) for x in command), flush=True)
    subprocess.run([str(x) for x in command], cwd=cwd, env=env, check=True)

def main():
    if not __debug__:
        raise RuntimeError("Run this assertion-based teaching suite without Python -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtl", action="store_true",
                        help="also run the Icarus Verilog testbench")
    parser.add_argument("--sanitizers", action="store_true",
                        help="also build C tests with supported ASan/UBSan flags")
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"),
                        help="C compiler executable (not a shell command)")
    parser.add_argument("--cxx", default=os.environ.get("CXX", "c++"),
                        help="C++ compiler executable (not a shell command)")
    args = parser.parse_args()
    if not shutil.which(args.cc):
        parser.error("C compiler not available")
    if not shutil.which(args.cxx):
        parser.error("C++ compiler not available")
    if args.rtl and not (shutil.which("iverilog") and shutil.which("vvp")):
        parser.error("--rtl requires iverilog and vvp on PATH")
    # Isolate the child environment from accidental global Python optimization.
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    with tempfile.TemporaryDirectory(prefix="master-prep-check-") as tmp:
        work = Path(tmp)
        for name in PYTHON_TESTS:
            run([sys.executable, ROOT/name], work, env)
        for name in C_TESTS:
            source = ROOT/name
            standard = "c17" if name == "host_stats_lab.c" else "c11"
            common = [args.cc, f"-std={standard}", "-Wall", "-Wextra", "-Werror",
                      "-Wpedantic", "-Wconversion"]
            modes = [("debug", ["-O0", "-g"]), ("release", ["-O2", "-DNDEBUG"])]
            if args.sanitizers:
                modes.append(("sanitizers", ["-O1", "-g",
                    "-fsanitize=address,undefined", "-fno-omit-frame-pointer"]))
            for mode, flags in modes:
                binary = work/(source.stem+"-"+mode)
                run(common+flags+[source,"-lm","-o",binary], work, env)
                run([binary], work, env)
        cpp_common = [args.cxx, "-std=c++17", "-Wall", "-Wextra", "-Werror",
                      "-Wpedantic", "-Wconversion"]
        for mode, flags in modes:
            binary = work/("modern-cpp-"+mode)
            run(cpp_common+flags+[ROOT/"modern_cpp.cpp","-o",binary], work, env)
            run([binary], work, env)
        if args.rtl:
            run(["sh", ROOT/"rtl"/"run_sim.sh"], work, env)
        else:
            print("RTL not requested; pass --rtl to run it.")
    print("PASS: requested standalone host checks (not target hardware tests)")

if __name__ == "__main__":
    main()
