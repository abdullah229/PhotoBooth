import os
import subprocess

# Get the current directory of this launcher script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Define relative paths to your scripts
modnet_script = os.path.join(BASE_DIR, "MODNet", "run_prog.py")
harmonizer_script = os.path.join(BASE_DIR, "Harmonizer", "try.py")
print(modnet_script)
print(harmonizer_script)
# Run the first script
print("Before  result")
result = subprocess.run(["python", modnet_script])
print(result)
# If the first script ran successfully (exit code 0)
if result.returncode == 0:
    print("run_prog.py finished successfully, now running try.py...")
    subprocess.run(["python", harmonizer_script])
else:
    print("run_prog.py failed. try.py will not run.")
