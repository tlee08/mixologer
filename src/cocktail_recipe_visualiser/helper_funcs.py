import json
import os

import cv2
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb

from . import Constants


def getFP(*path):
    rel_fp = os.path.split(__file__)[0]
    return os.path.join(rel_fp, *path)


def readConfigs(fp):
    try:
        with open(fp, "r") as f:
            return json.load(f)
    except Exception as e:
        raise Exception(e) from e


def renderSolidColour(colour, width, height):
    colour_arr = None  # format RGBA array
    # If the colour is in the format: "#000000"
    if isinstance(colour, str):
        colour_arr = np.array(to_rgb(colour)) * 255
        colour_arr = np.concatenate([colour_arr, [255]])
    elif isinstance(colour, list) or isinstance(colour, tuple):
        colour_arr = np.array(colour)
        if colour_arr.shape == (3,):
            colour_arr = np.concatenate([colour_arr, [255]])
        if colour_arr.shape != (4,):
            raise ValueError(
                f"Incorrect colour array format: given colour has shape {colour_arr.shape}"
            )
    # Rendering image matrix
    return np.full((height, width, 4), colour_arr, dtype=np.uint8)


def renderBlankCanvas(width, height):
    colour = (0, 0, 0, 0)
    return np.full((height, width, 4), colour, dtype=np.uint8)


def concatenateImages(img1, img2, anchor):
    anchpr = anchor.lower()
    if anchor in ["north", "n"]:
        result = cv2.vconcat([img2, img1])
    elif anchor in ["south", "s"]:
        result = cv2.vconcat([img1, img2])
    elif anchor in ["east", "e"]:
        result = cv2.hconcat([img1, img2])
    elif anchor in ["west", "w"]:
        result = cv2.hconcat([img2, img1])
    else:
        raise ValueError("Must be N, S, E, or W")
    return result.astype(np.uint8)


def resizeImage(img, width, height):
    # Getting correct aspect ratio if -1 is specified
    if width == -1 and height == -1:
        raise ValueError("Width and height cannot both be -1")
    if width == -1:
        ratio = height / img.shape[1]
        width = img.shape[0] * ratio
    if height == -1:
        ratio = height / img.shape[0]
        width = img.shape[1] * ratio
    # Resizing image
    return cv2.resize(img, (width, height))


def maskImage(img, mask):
    """
    Note that the opacity of each cell is the minimum between the img and mask
    """
    # Converting the mask matrix to a single channel
    if mask.shape[2] == 4:
        mask = mask[:, :, 3]
    if len(mask.shape) != 2:
        raise ValueError(f"Mask has invalid pixel shape: {mask.shape[2]}")
    # Masking the image
    img_masked = img.copy()
    img_masked[:, :, 3] = np.minimum(mask, img[:, :, 3])
    return img_masked.astype(np.uint8)


def padImage(img, north, south, east, west):
    """
    Pads with black transparent padding
    Could also update this function with concatenateImages
    """
    img = img.copy()
    pad = np.zeros((north, img.shape[1], 4))
    img = np.concatenate([pad, img], axis=0)
    pad = np.zeros((south, img.shape[1], 4))
    img = np.concatenate([img, pad], axis=0)
    pad = np.zeros((img.shape[0], east, 4))
    img = np.concatenate([img, pad], axis=1)
    pad = np.zeros((img.shape[0], west, 4))
    img = np.concatenate([pad, img], axis=1)
    return img.astype(np.uint8)


def overlayImage(img_bgnd, img_fgnd, x, y):
    # Getting localised area to overlay image onto. Will throw error if goes outside of bgnd bounds
    bgnd_local = img_bgnd[x : x + img_fgnd.shape[0], y : y + img_fgnd.shape[1]]
    # Calculating alpha blend
    alpha_f = img_fgnd[:, :, 3][:, :, np.newaxis]
    alpha_b = bgnd_local[:, :, 3][:, :, np.newaxis]
    alpha_f_norm = alpha_f / 255
    overlay_alpha = alpha_f * alpha_f_norm + alpha_b * (1 - alpha_f_norm)
    # Calculating RGB blend
    col_f = img_fgnd[:, :, :3]
    col_b = bgnd_local[:, :, :3]
    overlay_RGB = col_f * alpha_f_norm + col_b * (1 - alpha_f_norm)
    # Combining RGB and alpha
    overlay = np.concatenate([overlay_RGB, overlay_alpha], axis=2)
    # Rendering new image
    result = img_bgnd.copy()
    result[x : x + overlay.shape[0], y : y + overlay.shape[1]] = overlay
    return result.astype(np.uint8)


def roundedRectangle():
    pass


def innerGlassMask(r):
    pass


def visualise(img):
    plt.imshow(img)
