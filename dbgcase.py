import traceback, sys, os
os.chdir("/home/stefano/rb-cases")
sys.path.insert(0, "/home/stefano/rb-cases/tools")
try:
    exec(compile(open("/home/stefano/rb-cases/tools/display_cases.py").read(), "display_cases.py", "exec"), {"__name__": "__main__"})
except BaseException:
    with open("/home/stefano/rb-cases/dbg_tb_" + os.environ["RB_ONLY"].split("-")[-1] + ".txt", "w") as f:
        traceback.print_exc(file=f)
