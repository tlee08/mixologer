# %%
from Mixologer.CocktailV2 import Cocktail
from Mixologer.HelperFuncs import *
from Mixologer.Constants import *
import numpy as np


x = Cocktail("margarita")
# %%
res = x.renderStep(0)
visualise(res)
# %%
res = x.renderStep(1)
visualise(res)
# %%
res = x.renderCocktail()
visualise(res)
# Cocktail.visualise(img[100:1000, 500:2000])
# %%
recipe = x.readRecipe()
glass_name = recipe["steps"][0]["glass"]
ingredients = recipe["steps"][0]["ingredients"]
img = x.renderIngredientAnnotations(ingredients, glass_name)
visualise(img)
# %%
