# %%
import cv2
import numpy as np
import matplotlib.pyplot as plt

# %%
coupette = cv2.imread(
    r"/Users/timothylee/Desktop/playing_around/cocktail_recipe_visualiser/Mixologer/raw_images/coupette.png",
    flags=cv2.IMREAD_UNCHANGED,
)


# img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
# def f(x):
#     if x[3] > 0:
#         x[3] = 200
#     else:
#         x[3] = 0
#     return x


# np.apply_along_axis(f, 2, coupette)

# x = plt.figure(figsize=(10, 10))
# plt.imshow(coupette)
# %%
# coupette.shape is (2682, 2000, 4)
blue = (0, 0, 180, 255)
bgnd = np.full((3000, 3000, 4), blue, dtype=np.uint8)
# or bgnd[:, :, 2] = b

# x = plt.figure(figsize=(10, 10))
# plt.title("Background")
plt.imshow(bgnd)

# %%
green = (0, 180, 0, 255)
fgnd = np.full(coupette.shape, green, dtype=np.uint8)

# x = plt.figure(figsize=(10, 10))
# plt.title("Foreground")
plt.imshow(fgnd)
# %%
fgnd_masked = fgnd.copy()
fgnd_masked[:, :, 3] = coupette[:, :, 3]

# %%
# x and y vals to set the image to: (200, 100) i.e., 200 from top, 100 from left
x = 100
y = 100
bgnd_local = bgnd[x : x + fgnd_masked.shape[0], y : y + fgnd_masked.shape[1], :].copy()

# Calculating alpha blend
alpha_f = fgnd_masked[:, :, 3][:, :, np.newaxis]
alpha_b = bgnd_local[:, :, 3][:, :, np.newaxis]
alpha_f_norm = alpha_f / 255
result_overlay_alpha = alpha_f * alpha_f_norm + alpha_b * (1 - alpha_f_norm)

# Calculating RGB blend
result_overlay_RGB = fgnd_masked[:, :, :3] * alpha_f_norm + bgnd_local[:, :, :3] * (
    1 - alpha_f_norm
)

result_overlay = np.concatenate(
    [result_overlay_RGB, result_overlay_alpha], axis=2
).astype(np.uint8)

result = bgnd.copy()
result[
    x : x + result_overlay.shape[0], y : y + result_overlay.shape[1]
] = result_overlay
# %%
plt.imshow(result)
# %%
from matplotlib.colors import to_rgb

glass = {"name": "coupette", "colour": "#92f0ee"}

colour = to_rgb(glass["colour"])

# %%
np.array(colour) * 255
# %%

x = np.array([[[1, 2, 3], [2, 3, 4]], [[10, 20, 30], [100, 200, 300]]])
y = np.full((x.shape[0], x.shape[1], 1), [-8])
np.concatenate([x, y], axis=2)

# %%
np.concatenate([np.array([1, 2, 3]), [5]])

# %%
