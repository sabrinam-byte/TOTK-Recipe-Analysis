"""
Sabrina Mickley
CSE163
Final Project: recipe_analysis_plotly.py

This orders BOTW/TOTK ingredients using pandas, making a table of
recipe coverage by top-N ingredients for each game, and makes interactive
Plotly charts from the tables.
"""
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

FOLDER = Path(__file__).resolve().parent


def load_recipes(filename: str) -> list[dict]:
    """Converts the requirement CSV into one record per recipe."""
    df = pd.read_csv(FOLDER / filename)
    recipes = []
    for number, group in df.groupby("Recipe Number", sort=False):
        options = [
            {x.strip() for x in str(value).split("|") if x.strip()}
            for value in group["Options"] if pd.notna(value)
        ]
        detail = str(group.iloc[0]["Recipe Detail"]).strip()
        recipes.append({
            "number": number,
            "name": group.iloc[0]["Recipe"],
            "detail": "" if detail in ("nan", "-") else detail,
            "requirements": [x for x in options if x],
        })
    return recipes


def rank_ingredients(recipes: list[dict]) -> pd.DataFrame:
    """Counts how many distinct recipes can use each ingredient (a
    recipe using an ingredient multiple times only counts as one)."""
    counts = {}
    for recipe in recipes:
        for ingredient in set.union(set(), *recipe["requirements"]):
            counts[ingredient] = counts.get(ingredient, 0) + 1

    result = pd.DataFrame(
        [(name, count) for name, count in counts.items()],
        columns=["Ingredient", "Recipes Using"],
    ).sort_values(["Recipes Using", "Ingredient"], ascending=[False, True])
    result = result.reset_index(drop=True)
    result.insert(0, "Rank", range(1, len(result) + 1))
    result["Percent of Recipes"] = (
        result["Recipes Using"] / len(recipes) * 100
    ).round(1)

    return result


def count_details(recipes: list[dict], column_name: str) -> pd.DataFrame:
    """Counts the number of times a BOTW dish types or TOTK effects,
    depending on the input, is in the list of recipes."""
    counts = {}
    for recipe in recipes:
        detail = recipe["detail"]
        if detail:
            counts[detail] = counts.get(detail, 0) + 1
    return pd.DataFrame(
        sorted(counts.items(), key=lambda x: (-x[1], x[0])),
        columns=[column_name, "Recipes"],
    )


def check_coverage(recipes: list[dict], ranking: pd.DataFrame,
                   n: int) -> tuple[int, float, int]:
    """Given a set of ingredients, returns the number of makeable recipes, 
    percentage of makeable recipes, and distinct details."""
    selected = set(ranking["Ingredient"].head(n))
    made = [
        recipe for recipe in recipes
        if recipe["requirements"] and all(
            requirement & selected for requirement in recipe["requirements"]
        )
    ]
    details = {r["detail"] for r in made if r["detail"]}
    return len(made), len(made) / len(recipes) * 100, len(details)


def make_coverage_table(botw: list[dict], totk: list[dict], 
                        botw_rank: pd.DataFrame, 
                        totk_rank: pd.DataFrame) -> pd.DataFrame:
    """Calculates all four project metrics for n=1 through the largest possible list."""
    rows = []
    for n in range(1, max(len(botw_rank), len(totk_rank)) + 1):
        b_count, b_pct, b_types = check_coverage(botw, botw_rank, n)
        t_count, t_pct, t_effects = check_coverage(totk, totk_rank, n)
        rows.append({
            "N": n,
            "BOTW Recipes Makeable": b_count,
            "BOTW Percent": round(b_pct, 2),
            "BOTW Dish Types": b_types,
            "TOTK Recipes Makeable": t_count,
            "TOTK Percent": round(t_pct, 2),
            "TOTK Effects": t_effects,
        })
    return pd.DataFrame(rows)


def rankings_chart(botw_rank: pd.DataFrame, totk_rank: pd.DataFrame, 
                   botw_types: pd.DataFrame, 
                   totk_effects: pd.DataFrame) -> go.Figure:
    """Shows the top ingredient labels and recipe type/effect frequencies."""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("BOTW: Top 15 Ingredient Labels", "TOTK: Top 15 Ingredient Labels",
                        "BOTW: Recipes by Dish Type", "TOTK: Recipes by Effect"),
        vertical_spacing=0.13, horizontal_spacing=0.18,
    )
    charts = [
        (botw_rank.head(15), "Ingredient", "Recipes Using", 1, 1, "#2878B5"),
        (totk_rank.head(15), "Ingredient", "Recipes Using", 1, 2, "#E39C37"),
        (botw_types, "Dish Type", "Recipes", 2, 1, "#2878B5"),
        (totk_effects, "Effect", "Recipes", 2, 2, "#E39C37"),
    ]
    for table, label, value, row, col, color in charts:
        table = table.sort_values(value)
        fig.add_trace(go.Bar(
            x=table[value], y=table[label], orientation="h", text=table[value],
            textposition="outside", marker_color=color,
            hovertemplate=f"%{{y}}<br>{value}: %{{x}}<extra></extra>",
        ), row=row, col=col)
    fig.update_xaxes(title_text="Number of recipes")
    fig.update_yaxes(automargin=True)
    fig.update_layout(
        title="Ingredient Popularity and Recipe Categories",
        template="plotly_white", height=1250, width=1250,
        showlegend=False, margin=dict(l=150, r=60, t=100, b=50),
    )
    return fig


def coverage_chart(table: pd.DataFrame) -> go.Figure:
    """Visualizes the coverage data frame with a Plotly 
    slider to select the top-N value."""
    fig = make_subplots(
        rows=2, cols=2,
        specs=[[{"colspan": 2}, None], [{}, {}]],
        subplot_titles=("Percentage of Recipes Makeable", "BOTW: Dish Types Available",
                        "TOTK: Effects Available"),
        vertical_spacing=0.20, horizontal_spacing=0.18,
    )
    lines = [
        ("BOTW Percent", 1, 1, "BOTW recipes", "#2878B5"),
        ("TOTK Percent", 1, 1, "TOTK recipes", "#E39C37"),
        ("BOTW Dish Types", 2, 1, "BOTW dish types", "#2878B5"),
        ("TOTK Effects", 2, 2, "TOTK effects", "#E39C37"),
    ]
    for column, row, col, name, color in lines:
        fig.add_trace(go.Scatter(
            x=table["N"], y=table[column], mode="lines", name=name,
            line=dict(color=color, width=3),
        ), row=row, col=col)

    default_n = min(10, int(table["N"].max()))
    selected = table.loc[table["N"] == default_n].iloc[0]
    markers = [
        ("BOTW Percent", 1, 1, "#2878B5", "%"),
        ("TOTK Percent", 1, 1, "#E39C37", "%"),
        ("BOTW Dish Types", 2, 1, "#2878B5", ""),
        ("TOTK Effects", 2, 2, "#E39C37", ""),
    ]
    marker_ids = []
    for column, row, col, color, suffix in markers:
        marker_ids.append(len(fig.data))
        value = selected[column]
        label = f"{value:.1f}%" if suffix else str(int(value))
        fig.add_trace(go.Scatter(
            x=[default_n], y=[value], mode="markers+text", text=[label],
            textposition="top center", marker=dict(size=13, color=color),
            showlegend=False,
        ), row=row, col=col)

    frames, steps = [], []
    for _, point in table.iterrows():
        n = int(point["N"])
        frame_data = []
        for column, *_rest in markers:
            value = point[column]
            label = f"{value:.1f}%" if column.endswith("Percent") else str(int(value))
            frame_data.append(go.Scatter(x=[n], y=[value], text=[label]))
        frames.append(go.Frame(name=str(n), data=frame_data, traces=marker_ids))
        steps.append({
            "label": str(n), "method": "animate",
            "args": [[str(n)], {"mode": "immediate",
                    "frame": {"duration": 0, "redraw": True},
                    "transition": {"duration": 0}}],
        })

    fig.frames = frames
    fig.update_layout(
        title="What Can You Cook With the Top N Ingredients?",
        template="plotly_white", height=850, width=1150,
        margin=dict(l=85, r=55, t=100, b=145),
        sliders=[{
            "active": default_n - 1, "currentvalue": {"prefix": "Top N ingredients: "},
            "pad": {"t": 40}, "x": 0.06, "y": -0.10, "len": 0.88,
            "steps": steps,
        }],
        annotations=list(fig.layout.annotations) + [dict(
            x=0.5, y=-0.24, xref="paper", yref="paper", showarrow=False,
            text="The slider selects n separately from each game's ingredient ranking. ",
            font=dict(size=11),
        )],
    )
    fig.update_xaxes(title_text="Number of top ingredients (N)")
    fig.update_yaxes(title_text="Recipes makeable (%)", range=[0, 100], row=1, col=1)
    fig.update_yaxes(title_text="Dish types", rangemode="tozero", row=2, col=1)
    fig.update_yaxes(title_text="Effects", rangemode="tozero", row=2, col=2)
    return fig


def main() -> None:
    """Loads the recipe requirement CSVs and calls the functions
    defined above."""
    botw = load_recipes("BOTW_requirements_simple.csv")
    totk = load_recipes("TOTK_requirements_simple.csv")
    botw_rank, totk_rank = rank_ingredients(botw), rank_ingredients(totk)
    botw_types = count_details(botw, "Dish Type")
    totk_effects = count_details(totk, "Effect")
    coverage = make_coverage_table(botw, totk, botw_rank, totk_rank)

    botw_rank.to_csv(FOLDER / "BOTW_ingredient_ranking.csv", index=False)
    totk_rank.to_csv(FOLDER / "TOTK_ingredient_ranking.csv", index=False)
    botw_types.to_csv(FOLDER / "BOTW_dish_type_counts.csv", index=False)
    totk_effects.to_csv(FOLDER / "TOTK_effect_counts.csv", index=False)
    coverage.to_csv(FOLDER / "recipe_coverage_by_n.csv", index=False)


    rankings_chart(botw_rank, totk_rank, botw_types, totk_effects).write_html(
        FOLDER / "recipe_rankings_and_categories.html", include_plotlyjs=True)
    coverage_chart(coverage).write_html(
        FOLDER / "interactive_recipe_coverage.html", include_plotlyjs=True)


if __name__ == "__main__":
    main()
