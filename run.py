# C:\Users\Windows 10\Desktop\TCC\sugarcane_agents\run.py
from sugarcane_agents.main import main
import sys
import os

# PRIMEIRO, ajuste o sys.path
project_src_path = os.path.join(os.path.dirname(__file__), "src")
if project_src_path not in sys.path:
    sys.path.insert(0, project_src_path)

# DEPOIS, faça a importação que depende desse path

if __name__ == "__main__":
    main()
