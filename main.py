import shutil, os
os.makedirs("/output", exist_ok=True)
shutil.copyfile("/bot/PREDICTED.json", "/output/PREDICTED.json")
