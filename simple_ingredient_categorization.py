"""
Sabrina Mickley
CSE163
Final Project: simple_ingredient_categorization.py
This file contains functions to clean the data entries 
and standardize ingredient names into broad categories for analysis.
"""

import re
from pathlib import Path
import pandas as pd


HERE = Path(__file__).resolve().parent


CATEGORY_ALIASES = {
    "any fruit": "Fruit",
    "any other fruit": "Fruit",
    "other fruits": "Fruit",
    "4 different fruits": "Fruit",
    "any 4 different fruits": "Fruit",
    "any mushroom": "Mushroom",
    "any 4 different mushrooms": "Mushroom",
    "any fish": "Fish",
    "any 4 different fish": "Fish",
    "any seafood": "Seafood",
    "other seafood": "Seafood",
    "any snail or crab": "Seafood",
    "any vegetable": "Plant",
    "vegetable / herb / flower": "Plant",
    "herb / vegetable / flower": "Plant",
    "any 4 different vegetable / herb / flower": "Plant",
    "any meat": "Meat",
    "any 4 different meat": "Meat",
    "any raw meat": "Meat",
    "raw meat" : "Meat",
    "tier 1 meat": "Meat",
    "tier 2 meat": "Meat",
    "tier 3 meat": "Meat",
    "any nut": "Nut",
    "any nuts": "Nut",
}


SHORT_NAMES = {
    "bird": "Poultry",
    "raw bird": "Poultry",
    "raw bird drumstick": "Poultry",
    "raw bird thigh": "Poultry",
}


def clean_label(label: str) -> str:
    """Remove extra spaces and standardize capitalization for matching"""
    return re.sub(r"\s+", " ", str(label)).strip()


def standardize_one(label: str) -> str:
    """Returns a broad category when known and keeps the ingredient name otherwise."""
    label = clean_label(label)
    key = label.casefold()
    if key in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[key]
    if key in SHORT_NAMES:
        return SHORT_NAMES[key]
    return label


def get_requirements(label: str) -> list:
    """Returns a list of requirements.
    A slash or 'or' means one option is enough. An ampersand means both
    sides are required, so it creates two separate requirements.
    """
    label = clean_label(label)
    if not label or label == "-" or label.casefold() == "nan":
        return []

    if label.casefold() in CATEGORY_ALIASES:
        return [[standardize_one(label)]]

    required_parts = re.split(r"\s*&\s*", label)
    requirements = []

    for part in required_parts:
        options = re.split(r"\s*/\s*|\s+or\s+", part, flags=re.IGNORECASE)
        options = [standardize_one(option) for option in options if option.strip()]
        if options:
            requirements.append(options)

    return requirements


def make_recipe_table(data: pd.DataFrame, game: str, name_column: str, 
                      detail_column: str, ingredient_columns: list) -> pd.DataFrame:
    """Makes one row per recipe requirement, keeping OR options together"""
    rows = []

    for recipe_number, (_, recipe) in enumerate(data.iterrows()):
        requirement_number = 0

        for column in ingredient_columns:
            for options in get_requirements(recipe[column]):
                rows.append({
                    "Game": game,
                    "Recipe Number": recipe_number,
                    "Recipe": recipe[name_column],
                    "Recipe Detail": recipe[detail_column],
                    "Requirement Number": requirement_number,
                    "Options": " | ".join(options),
                    "Original Label": clean_label(recipe[column]),
                })
                requirement_number += 1

    return pd.DataFrame(rows)


botw = pd.read_csv(HERE / "BOTW Recipes Expanded.csv", header=None,
                   names=["Dish Type", "Name", "Ing1", "Ing2", "Ing3", "Ing4", "Ing5"])

botw = botw.dropna(subset=["Dish Type"])
botw = botw[botw["Dish Type"] != "BREATH OF THE WILD RECIPES"]
botw = botw[botw["Dish Type"] != "MONSTER FOODS"]
botw["Name"] = botw["Name"].fillna(botw["Dish Type"])
botw["Dish Type"] = botw["Dish Type"].str.title()

botw_requirements = make_recipe_table(
    botw, "BOTW", "Name", "Dish Type",
    ["Ing1", "Ing2", "Ing3", "Ing4", "Ing5"]
)
botw_requirements.to_csv(HERE / "BOTW_requirements_simple.csv", index=False)


totk = pd.read_csv(HERE / "Data Spreadsheet for Tears of the Kingdom (1.4.0) - Food.csv")
totk = totk[totk["Cooking Method"] == "Cooking Pot"].copy()
totk = totk[totk["Name"] != "Dubious Food"]

totk_requirements = make_recipe_table(
    totk, "TOTK", "Name", "Effect",
    ["Required Ingredient 1", "Required Ingredient 2", "Required Ingredient 3",
     "Required Ingredient 4", "Required Ingredient 5"]
)
totk_requirements.to_csv(HERE / "TOTK_requirements_simple.csv", index=False)

all_requirements = pd.concat([botw_requirements, totk_requirements], ignore_index=True)
all_requirements.to_csv(HERE / "all_requirements_simple.csv", index=False)
