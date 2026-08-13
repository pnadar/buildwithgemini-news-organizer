# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import math
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types


MODEL = "gemini-3.6-flash"


def calculate(expression: str) -> str:
    """Evaluates a mathematical expression.

    Args:
        expression: Mathematical expression string, e.g. '2 + 2', 'sqrt(16)', 'sin(pi/2)', '2**10'.

    Returns:
        The evaluated result as a string or an error message.
    """
    try:
        # Provide a safe math context
        allowed_names = {
            k: v for k, v in math.__dict__.items() if not k.startswith("__")
        }
        allowed_names.update({"abs": abs, "round": round, "max": max, "min": min, "pow": pow})
        result = eval(expression, {"__builtins__": None}, allowed_names)
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression '{expression}': {str(e)}"


def convert_units(value: float, from_unit: str, to_unit: str) -> str:
    """Converts a numeric value from one unit to another.

    Supported categories:
    - Temperature: celsius (C), fahrenheit (F), kelvin (K)
    - Length: meters (m), kilometers (km), centimeters (cm), millimeters (mm), miles (mi), feet (ft), inches (in)
    - Weight: kilograms (kg), grams (g), pounds (lbs), ounces (oz)

    Args:
        value: The numerical value to convert.
        from_unit: Unit to convert from (e.g., 'celsius', 'C', 'km', 'miles', 'kg', 'lbs').
        to_unit: Unit to convert to (e.g., 'fahrenheit', 'F', 'meters', 'ft', 'g', 'oz').

    Returns:
        A string displaying the converted result.
    """
    f = from_unit.strip().lower()
    t = to_unit.strip().lower()

    # Temperature
    temp_units = {"celsius": "c", "c": "c", "fahrenheit": "f", "f": "f", "kelvin": "k", "k": "k"}
    if f in temp_units and t in temp_units:
        f_code, t_code = temp_units[f], temp_units[t]
        # Normalize to Celsius first
        if f_code == "c":
            c_val = value
        elif f_code == "f":
            c_val = (value - 32) * 5 / 9
        else: # k
            c_val = value - 273.15

        # Convert Celsius to target
        if t_code == "c":
            res = c_val
        elif t_code == "f":
            res = c_val * 9 / 5 + 32
        else: # k
            res = c_val + 273.15
        return f"{value} {from_unit} = {round(res, 4)} {to_unit}"

    # Length (base unit: meters)
    length_to_m = {
        "m": 1.0, "meters": 1.0, "meter": 1.0,
        "km": 1000.0, "kilometers": 1000.0, "kilometer": 1000.0,
        "cm": 0.01, "centimeters": 0.01, "centimeter": 0.01,
        "mm": 0.001, "millimeters": 0.001, "millimeter": 0.001,
        "mi": 1609.344, "miles": 1609.344, "mile": 1609.344,
        "ft": 0.3048, "feet": 0.3048, "foot": 0.3048,
        "in": 0.0254, "inches": 0.0254, "inch": 0.0254,
    }
    if f in length_to_m and t in length_to_m:
        meters = value * length_to_m[f]
        res = meters / length_to_m[t]
        return f"{value} {from_unit} = {round(res, 4)} {to_unit}"

    # Weight (base unit: kilograms)
    weight_to_kg = {
        "kg": 1.0, "kilograms": 1.0, "kilogram": 1.0,
        "g": 0.001, "grams": 0.001, "gram": 0.001,
        "lbs": 0.45359237, "lb": 0.45359237, "pounds": 0.45359237, "pound": 0.45359237,
        "oz": 0.028349523125, "ounces": 0.028349523125, "ounce": 0.028349523125,
    }
    if f in weight_to_kg and t in weight_to_kg:
        kg = value * weight_to_kg[f]
        res = kg / weight_to_kg[t]
        return f"{value} {from_unit} = {round(res, 4)} {to_unit}"

    return f"Error: Unsupported unit conversion from '{from_unit}' to '{to_unit}'."


root_agent = Agent(
    name="calculator_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="You are a helpful Calculator and Unit Converter Assistant. Use the `calculate` tool for math computations and `convert_units` tool for converting measurements (temperature, length, weight). Provide clear, step-by-step explanations when helpful.",
    tools=[calculate, convert_units],
)

app = App(
    root_agent=root_agent,
    name="app",
)

