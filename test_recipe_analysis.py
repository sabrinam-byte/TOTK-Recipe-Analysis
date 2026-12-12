"""Sabrina Mickley
CSE163
Final Project: test_recipe_analysis.py
This file contains tests for the functions in 
simple_ingredient_categorization.py and recipe_analysis_plotly.py.
"""

import pandas as pd

from simple_ingredient_categorization import (
    clean_label,
    get_requirements,
    standardize_one,
)
from recipe_analysis_plotly import (
    check_coverage,
    count_details,
    load_recipes,
    rank_ingredients,
)


def ingredient_categorization_tests():
    """
    Tests the functions in simple_ingredient_categorization.py
    """
    assert get_requirements("") == []

    assert get_requirements("-") == []

    assert get_requirements(float("nan")) == []

    assert clean_label("  Fresh   Milk  ") == "Fresh Milk"

    assert standardize_one("Any Fruit") == "Fruit"

    assert get_requirements("Goat Butter & Fresh Milk") == [
        ["Goat Butter"], ["Fresh Milk"]]

    assert get_requirements("Apple / Wildberry") == [["Apple",
                                                      "Wildberry"]]

    assert get_requirements("Any 4 Different Vegetable / Herb / Flower"
                            ) ==  [["Plant"]]



def test_load_recipes_groups_requirement_rows():
    """
    Tests that load_recipes groups requirement rows for the same recipe
    """
    sample_rows = pd.DataFrame([
        {
            "Recipe Number": 0,
            "Recipe": "Test Soup",
            "Recipe Detail": "Soup",
            "Options": "Apple | Wildberry",
        },
        {
            "Recipe Number": 0,
            "Recipe": "Test Soup",
            "Recipe Detail": "Soup",
            "Options": "Milk",
        },
    ])

    sample_rows.to_csv("toy_requirements.csv", index=False)
    result = load_recipes("toy_requirements.csv")

    assert len(result) == 1
    assert result[0]["name"] == "Test Soup"
    assert result[0]["detail"] == "Soup"
    assert result[0]["requirements"] == [
        {"Apple", "Wildberry"},
        {"Milk"},
    ]


sample_recipes = [
    {
        "number": 0,
        "name": "Apple Milk Soup",
        "detail": "Soup",
        "requirements": [
            {"Apple", "Wildberry"},
            {"Milk"},
            {"Milk"},
        ],
    },
    {
        "number": 1,
        "name": "Apple Milk Dessert",
        "detail": "Dessert",
        "requirements": [{"Apple"}, {"Milk"}],
    },
    {
        "number": 2,
        "name": "Wildberry Snack",
        "detail": "Snack",
        "requirements": [{"Wildberry"}],
    },
]


def test_ranking_counts_each_ingredient_once_per_recipe():
    """
    Tests that rank_ingredients counts each ingredient only once per recipe
    using the sample_recipes defined above.
    """
    ranking = rank_ingredients(sample_recipes)
    counts = dict(zip(ranking["Ingredient"], ranking["Recipes Using"]))

    assert counts == {"Apple": 2, "Milk": 2, "Wildberry": 2}
    assert ranking.iloc[0]["Ingredient"] == "Apple"
    assert abs(ranking.iloc[0]["Percent of Recipes"] - 66.7) < 0.01


def test_detail_counts_count_recipes():
    """
    Tests that count_details counts the number of recipes for each detail
    using the sample_recipes defined above."""
    result = count_details(sample_recipes, "Dish Type")
    counts = dict(zip(result["Dish Type"], result["Recipes"]))

    assert counts == {"Soup": 1, "Dessert": 1, "Snack": 1}


def test_coverage_requires_every_required_slot():
    """
    Tests that check_coverage requires every required slot to be satisfied
    using the sample_recipes defined above.
"""
    ranking = rank_ingredients(sample_recipes)

    one_item_result = check_coverage(sample_recipes, ranking, 1)
    assert one_item_result[0] == 0

    two_item_result = check_coverage(sample_recipes, ranking, 2)
    assert two_item_result[0] == 2
    assert abs(two_item_result[1] - (200 / 3)) < 0.01
    assert two_item_result[2] == 2

    all_items_result = check_coverage(sample_recipes, ranking, 3)
    assert all_items_result == (3, 100.0, 3)


def test_real_data_totals_and_full_coverage():
    """
    Tests that the actual data files have the expected number of recipes,
    ingredients, and details, and that full coverage is achieved when
    using all ingredients."""
    botw = load_recipes("BOTW_requirements_simple.csv")
    totk = load_recipes("TOTK_requirements_simple.csv")

    botw_ranking = rank_ingredients(botw)
    totk_ranking = rank_ingredients(totk)

    assert len(botw) == 101
    assert len(totk) == 159
    assert len(botw_ranking) == 41
    assert len(totk_ranking) == 65
    assert len(count_details(botw, "Dish Type")) == 30
    assert len(count_details(totk, "Effect")) == 13

    botw_full = check_coverage(botw, botw_ranking, len(botw_ranking))
    totk_full = check_coverage(totk, totk_ranking, len(totk_ranking))
    assert botw_full[0] == len(botw)
    assert totk_full[0] == len(totk)
    assert botw_full[1] == 100.0
    assert totk_full[1] == 100.0


if __name__ == "__main__":

    ingredient_categorization_tests()

    test_load_recipes_groups_requirement_rows()
    test_ranking_counts_each_ingredient_once_per_recipe()
    test_detail_counts_count_recipes()
    test_coverage_requires_every_required_slot()

    test_real_data_totals_and_full_coverage()
