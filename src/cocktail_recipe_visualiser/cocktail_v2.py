import json
import os

import cv2
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb

from .constants import *
from .helper_funcs import *


class Cocktail:
    def __init__(self, name):
        self.name = name
        # self.ingredients = {}
        # self.glasses = {}
        # self.steps = []

    def readRecipe(self, name=None):
        if name is None:
            name = self.name
        # TODO: need to make the relative path work
        fp = getFP("data", "recipes", f"{name}.json")
        return readConfigs(fp)

    def readGlassConfigs(self, glass_name):
        fp = getFP("data", "glasses", f"{glass_name}.json")
        return readConfigs(fp)

    def readBackgroundConfigs(self, background_name):
        fp = getFP("data", "backgrounds", f"{background_name}.json")
        return readConfigs(fp)

    def readIngredientConfigs(self, ingredient_name):
        fp = getFP("data", "ingredients.json")
        configs = readConfigs(fp)
        if ingredient_name in configs:
            return configs[ingredient_name]
        configs = self.readRecipe()["steps"]
        for i in configs:
            if ingredient_name in i["output"]:
                return i["output"][ingredient_name]
        raise ValueError(
            "No ingredient with that name in preset or custom drink configs"
        )

    def readImage(self, img_name):
        fp = getFP("raw_images", f"{img_name}.png")
        return cv2.imread(fp, flags=cv2.IMREAD_UNCHANGED)

    def renderCocktail(self):
        imgs = list()
        for i in np.arange(len(self.readRecipe()["steps"])):
            imgs.append(self.renderStep(i))

        img = None
        for i in imgs:
            if img is None:
                img = i
            else:
                img = padImage(img, 0, 0, 200, 0)
                img = concatenateImages(img, i, "e")
        return img

    def renderStep(self, n):
        # Rendering background
        step = self.readRecipe()["steps"][n]
        bgnd_img = self.renderBackground(step["background"])
        # Rendering glass
        glass_img = self.renderGlass(step["glass"])
        # Rendering ingredients
        ingr_img = self.renderIngredients(step["ingredients"], step["glass"])
        # Rendering ingredient annotations
        annot_img = self.renderIngredientAnnotations(step["ingredients"], step["glass"])
        # Overlaying the images together
        result = overlayImage(bgnd_img, glass_img, 0, 0)
        result = overlayImage(result, ingr_img, 0, 0)
        result = overlayImage(result, annot_img, 0, 0)
        return result

    def renderBackground(self, background_name):
        # Getting configs
        background = self.readBackgroundConfigs(background_name)
        # Rendering background
        bgnd_img = renderSolidColour(background["colour"], IMG_WIDTH, IMG_HEIGHT)
        return bgnd_img

    def renderGlass(self, glass_name):
        # Getting configs
        glass = self.readGlassConfigs(glass_name)
        # Rendering glass
        # Getting masking image
        mask = self.readImage(glass_name)
        mask = resizeImage(mask, IMG_WIDTH, IMG_HEIGHT)
        # Getting glass colour image
        glass_img = renderSolidColour(glass["colour"], IMG_WIDTH, IMG_HEIGHT)
        # Masking colour image
        glass_img = maskImage(glass_img, mask)
        return glass_img

    def renderIngredients(self, ingredients, glass_name):
        # Getting configs
        glass = self.readGlassConfigs(glass_name)
        # Rendering colours
        img = None
        for i, v in ingredients.items():
            i_configs = self.readIngredientConfigs(i)
            colour = i_configs["colour"]
            height = v * glass["ml_px"]
            img_new = renderSolidColour(colour, IMG_WIDTH, height)
            if img is None:
                img = img_new
            else:
                img = concatenateImages(img, img_new, "north")
        if img is None:
            raise ValueError("image is None")
        # Padding colours to correct position within entire image
        bottom = glass["bottom_px"]
        img_h = img.shape[0]
        img = padImage(img, IMG_HEIGHT - bottom - img_h, bottom, 0, 0)
        # Masking colours to the glass's outline
        mask = self.readImage(glass_name)
        mask = resizeImage(mask, IMG_WIDTH, IMG_HEIGHT)
        img = maskImage(img, mask)
        return img

    def renderIngredientAnnotations(self, ingredients, glass_name):
        # Getting configs
        glass = self.readGlassConfigs(glass_name)
        # Rendering annotations
        img = None
        for i, v in ingredients.items():
            # Getting configs and values, like line endpoints
            i_configs = self.readIngredientConfigs(i)
            height = v * glass["ml_px"]
            img_new = renderBlankCanvas(IMG_WIDTH, height)
            text_width = (
                cv2.getTextSize(i, FONT_FACE, FONT_SIZE, FONT_THICKNESS)[0][0]
                + FONT_PADDING_E
            )
            # Rendering line
            img_new = cv2.line(
                img_new,
                (int(IMG_WIDTH / 2), int(height / 2)),
                (IMG_WIDTH, int(height / 2)),
                LINE_COL,
                LINE_THICKNESS,
            )
            # Rendering text
            img_new = cv2.putText(
                img_new,
                i,
                (IMG_WIDTH - text_width, int(height / 2 - FONT_PADDING_S)),
                FONT_FACE,
                FONT_SIZE,
                FONT_COL,
                FONT_THICKNESS,
            )
            if img is None:
                img = img_new
            else:
                img = concatenateImages(img, img_new, "north")
        # Padding colours to correct position within entire image
        bottom = glass["bottom_px"]
        img_h = img.shape[0]
        img = padImage(img, IMG_HEIGHT - bottom - img_h, bottom, 0, 0)
        return img
