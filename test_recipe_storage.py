from recipe_storage import save_recipe, get_saved_recipes

sample_recipe = {
    "dish_name": "Masala Chai",
    "ingredients": [
        {
            "name": "Milk",
            "quantity": "1",
            "unit": "cup",
            "notes": ""
        }
    ],
    "instructions": [
        "Boil milk.",
        "Add tea leaves and spices."
    ]
}

recipe_id = save_recipe(sample_recipe)

if recipe_id:
    print("Recipe saved successfully!")
    print("Recipe ID:", recipe_id)

    recipes = get_saved_recipes()

    print("\nSaved recipes:")
    for recipe in recipes:
        print(recipe["dish_name"])
else:
    print("Recipe storage failed!")