import pyautogui
import time
import pyperclip
import os
import re
import optuna
import csv

TABS_Y = 55

FILE_X = 10
ANALYSIS_X = 50
UPPER_TAB_Y = 30
OPEN_DESIGN_Y = 80
OPEN_CONFIG_Y = 120
WILL_IT_FLY_Y = 80


def check_fly() -> str:
    pyautogui.moveTo(ANALYSIS_X, UPPER_TAB_Y)
    pyautogui.click()
    pyautogui.moveTo(ANALYSIS_X, WILL_IT_FLY_Y)
    pyautogui.click()
    pyautogui.moveTo(50, 120)
    pyautogui.click(button="secondary")
    pyautogui.moveRel(10, 140)
    pyautogui.click()
    pyautogui.hotkey("ctrl", "c")
    return pyperclip.paste()


def load_design(path: str):
    pyautogui.moveTo(FILE_X, UPPER_TAB_Y)
    pyautogui.click()
    pyautogui.moveTo(FILE_X, OPEN_DESIGN_Y)
    pyautogui.click()
    pyautogui.press("left")
    pyautogui.press("enter")
    time.sleep(0.5)
    pyautogui.write(path)
    pyautogui.press("enter")


def load_config(path: str):
    pyautogui.moveTo(FILE_X, UPPER_TAB_Y)
    pyautogui.click()
    pyautogui.moveTo(FILE_X, OPEN_CONFIG_Y)
    pyautogui.click()
    time.sleep(0.5)
    pyautogui.write(path)
    pyautogui.press("enter")


def parse_info(info: str) -> float:
    if "It will fly!" not in info:
        return float("nan")
    return float(re.findall(r"Aery Evaluation Number:\s*(-?\d+)", info)[0])


def objective(trial: optuna.Trial):
    changed_config = {
        "Fuselage Length (cm)": trial.suggest_float("fuselage_length", 5.16, 30),
        "Wing X Location (cm)": trial.suggest_float("wing_location", 0, 30),
        "Stabilizer X Location (cm)": trial.suggest_float("stabilizer_location", 0, 30),
        "Vertical Tail X Location (cm)": trial.suggest_float("vtail_location", 0, 30),
        "Mass at the nose (g)": trial.suggest_float("nose_mass", 0, 30),
        # "Throwing Velocity (km/hr)": trial.suggest_float("velocity", 5, 40),
        "Wing Span (cm)": trial.suggest_float("wing_span", 1, 30),
        "Wing Root Chord (cm)": trial.suggest_float("wing_root_chord", 1, 7.5),
        "Wing Taper Ratio": trial.suggest_float("wing_taper_ratio", 0.4, 1),
        "Wing LE Angle (deg.)": trial.suggest_float("wing_le_angle", 0, 30),
        "Stabilizer Span (cm)": trial.suggest_float("stabilizer_span", 1, 130),
        "Stabilizer Root Chord (cm)": trial.suggest_float(
            "stabilizer_root_chord", 1, 12
        ),
        "Stabilizer Taper Ratio": trial.suggest_float("stabilizer_taper_ratio", 0.4, 1),
        "Stabilizer LE Angle (deg.)": trial.suggest_float("stabilizer_le_angle", 0, 30),
        "Vertical Tail Height (cm)": trial.suggest_float("vtail_height", 1, 130),
        "Vertical Tail Root Chord (cm)": trial.suggest_float("vtail_root_chord", 1, 12),
        "Vertical Tail Taper Ratio": trial.suggest_float("vtail_taper_ratio", 0.4, 1),
        "Vertical Tail LE Angle (deg.)": trial.suggest_float("vtail_le_angle", 0, 30),
    }

    with open("design.ae", "r") as file:
        reader = csv.reader(file)
        config = dict(reader)
        for k, v in config.items():
            try:
                config[k] = float(v)
                config[k] = int(v)
            except:
                pass
        for k, v in changed_config.items():
            assert k in config
            config[k] = v
    with open("design.ae", "w", newline="") as file:
        writer = csv.writer(file, quoting=csv.QUOTE_STRINGS)
        writer.writerows(list(config.items()))

    load_design(os.path.join(os.getcwd(), "design.ae"))
    return parse_info(check_fly())

# TODO: Import from file
initial_config = {
    "fuselage_length": 22.150341539535095,
    "wing_location": 16.89514711554353,
    "stabilizer_location": 6.853505219889647,
    "vtail_location": 19.14684363067212,
    "nose_mass": 5.64096213577054,
    "wing_span": 21.074207655938167,
    "wing_root_chord": 3.5252752867815387,
    "wing_taper_ratio": 0.8490076586626192,
    "wing_le_angle": 28.622456722605953,
    "stabilizer_span": 36.17533780292218,
    "stabilizer_root_chord": 3.4779254265001485,
    "stabilizer_taper_ratio": 0.41822860859041666,
    "stabilizer_le_angle": 6.68667479924024,
    "vtail_height": 96.25328111237718,
    "vtail_root_chord": 2.1022881233313173,
    "vtail_taper_ratio": 0.9217086854621032,
    "vtail_le_angle": 10.024625316551807,
}

time.sleep(2)
load_config(os.path.join(os.getcwd(), "config.cfg"))
sampler = optuna.samplers.CmaEsSampler(x0=initial_config, sigma0=0.05)
study = optuna.create_study(direction="maximize", sampler=sampler)
study.optimize(objective, n_trials=1)
