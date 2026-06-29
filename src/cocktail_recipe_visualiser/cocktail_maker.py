# %%
import json

import cv2
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from .cocktail import Cocktail

#  %%


class CocktailMaker:
    def __init__(self, constants: str, img_files: str, ingredients: str):
        with open(constants, "r") as f:
            self.constants = json.load(f)
        with open(img_files, "r") as f:
            self.img_files = json.load(f)
        with open(ingredients, "r") as f:
            self.ingredients = json.load(f)

    def make_cocktail(self, name, recipe):
        # Setting up cocktail object
        cocktail = Cocktail(name, recipe)

        # Importing necessary raw ingredients for cocktail
        cocktail.initialise_ingredients(self.ingredients)

        # Making cocktail recipe graphics
        cocktail.visualise()

        # drink_imgs = []
        # recipe_outputs = {}
        #
        # for step in recipe:
        #     img, output = self.make_cocktail_step(step, recipe_outputs)
        #     drink_imgs.append(img)
        #     recipe_outputs.update(output)
        #
        # return drink_imgs

    def make_cocktail_step(self, step, recipe_outputs):
        container = step["container"]
        ingredients = step["ingredients"]
        output = step["output"]

        background_img = Image.new(
            "RGB",
            (self.constants["img_width"], self.constants["img_height"]),
            (255, 255, 255, 255),
        )

        container_img = Image.open(self.img_files[container]).resize(
            background_img.size
        )
        background_img.paste(container_img, mask=container_img.split()[3])
        background_img.convert("L")

        drink_img = Image.new(
            "RGBA",
            (self.constants["img_width"], self.constants["img_height"]),
            (0, 0, 0, 0),
        )

        offset = 0
        for i in ingredients:
            volume = ingredients[i]
            if i in self.ingredients:
                ingredient = self.ingredients[i]
            elif i in recipe_outputs:
                ingredient = recipe_outputs[i]
            else:
                print("{} does not exist as an ingredient".format(i))
                continue
            print(i, ingredient)
            col_img = Image.new(
                "RGBA",
                (self.constants["img_width"], volume * self.constants["ml_height"]),
                ingredient["colour"],
            )
            drink_img.paste(im=col_img, box=(0, offset))
            offset += volume * self.constants["ml_height"]

        drink_img = Image.composite(drink_img, background_img, container_img)

        return (drink_img, output)


# %%
maker = CocktailMaker(
    "data/constants.json", "data/img_files.json", "data/ingredients.json"
)

# %%

with open("data/drinks_list.json", "r") as f:
    drinks_list = json.load(f)

margarita = maker.make_cocktail("Margarita", drinks_list["Margarita"])
# for i in margarita:
#     i.show()

# %%

# '''
# MASKING IMAGE USING CUSTOM OUTLINE
# '''
#
# base_img = Image.new("RGBA", (3000, 3000), "white")
#
# cup_img = Image.open("raw_images/coupette_outline.png")
#
# col_img = Image.new("RGBA", cup_img.size, "#5212a2")
# # %%
# base_img_cp = base_img.copy()
# base_img_cp.paste(im=col_img, box=(200, 500), mask=cup_img)n
# base_img_cp.show()
#
# '''
# STACKING COLOURS UP ON THE SAME IMAGE
# '''
#
# # %%
# width = 1000
#
# base_img = Image.new("RGBA", (width, 1500), "white")
# base_img_cp = base_img.copy()
#
# red_img = Image.new("RGBA", (width, 500), "#ff0000")
# green_img = Image.new("RGBA", (width, 1000), "#00ff00")
# blue_img = Image.new("RGBA", (width, 500), "#0000ff")
#
# base_img_cp.paste(im=red_img, box=(0, 0))
# base_img_cp.paste(im=green_img, box=(0, red_img.size[1]))
# base_img_cp.paste(im=blue_img, box=(0, 1000))
#
# base_img_cp.show()


# {
#   "Margarita" : {
#     "fine strain": {
#       "shake": {
#         "Tequila": 45,
#         "Cointreau": 15,
#         "Lime Juice": 30,
#         "Simple Syrup": 15
#       }
#     }
#   }
# }
