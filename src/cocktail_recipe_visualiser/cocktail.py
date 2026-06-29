# %%
import json

from PIL import Image

#  %%


class Cocktail:
    def __init__(self, name, recipe):
        self.name = name
        self.recipe = recipe
        self.ingredients = {}
        self.drink_imgs = []

    def initialise_ingredients(self, raw_ingredients):
        """
        Sets ingredients list
        Throws error if ingredient does not exist (up to the current step of the cocktail recipe)
        """

        # Iterating through the steps of the recipe and adding ingredients to list
        for i in range(len(self.recipe)):
            step = self.recipe[i]
            if "ingredients" not in step:
                raise ValueError("ingredients list should be in step {}".format(i))
            # Adding raw ingredients to cocktail's ingredients list
            for j in step["ingredients"]:
                if j in self.ingredients:
                    pass
                elif j in raw_ingredients:
                    self.ingredients[j] = raw_ingredients[j]
                else:
                    raise ValueError(
                        "ingredient {} does not exist up to step {}".format(j, i)
                    )
            # Adding intermediate ingredients to cocktail's ingredients list
            for j in step["output"]:
                self.ingredients[j] = step["output"][j]

    def visualise():
        pass
