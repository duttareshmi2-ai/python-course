import cv2
import numpy as np
import threading
import time

# -----------------------------
# PART 1: Get photo ready for AI
# RGB, 0-1 scaling, picture axis
# -----------------------------
def prepare_image(path):
    img = cv2.imread(path)

    if img is None:
        raise FileNotFoundError("Image not found!")

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 255.0

    batch = np.expand_dims(img, axis=0)

    print("Shape for AI:", batch.shape)
    return batch


# -----------------------------
# PART 2: One AI creates
# three poster styles
# -----------------------------
def dream_style(img):
    dream = img.copy()
    dream[:, :, 0] *= 1.4
    dream = np.clip(dream, 0, 1)
    return dream


def cyber_style(img):
    cyber = img.copy()
    cyber[:, :, 1] *= 1.5
    cyber[:, :, 2] *= 1.5
    cyber = np.clip(cyber, 0, 1)
    return cyber


def vintage_style(img):
    vintage = img.copy()

    sepia = np.array([
        [0.393, 0.769, 0.189],
        [0.349, 0.686, 0.168],
        [0.272, 0.534, 0.131]
    ])

    vintage = vintage @ sepia.T
    vintage = np.clip(vintage, 0, 1)
    return vintage


# -----------------------------
# PART 3: Keep student real
# Matte blend idea
# -----------------------------
def blend_student(original, style):
    alpha = 0.65

    result = cv2.addWeighted(
        original.astype(np.float32),
        alpha,
        style.astype(np.float32),
        1 - alpha,
        0
    )
    return np.clip(result, 0, 1)


# -----------------------------
# PART 4: Measure pictures/sec
# with and without threads
# -----------------------------
def process_style(name, image):
    start = time.time()

    if name == "Dream":
        output = dream_style(image)
    elif name == "Cyber":
        output = cyber_style(image)
    else:
        output = vintage_style(image)

    output = blend_student(image, output)

    filename = f"{name}_poster.jpg"

    cv2.imwrite(
        filename,
        cv2.cvtColor((output * 255).astype(np.uint8),
                     cv2.COLOR_RGB2BGR)
    )

    print(f"{filename} saved")

    return time.time() - start


# MAIN
image = prepare_image("student.jpg")[0]

print("\nWITHOUT THREADS")
start = time.time()

process_style("Dream", image)
process_style("Cyber", image)
process_style("Vintage", image)

normal_time = time.time() - start

print(f"Time = {normal_time:.3f} sec")
print(f"Pictures/sec = {3/normal_time:.2f}")

print("\nWITH THREADS")

start = time.time()

threads = [
    threading.Thread(target=process_style,
                     args=("Dream", image)),
    threading.Thread(target=process_style,
                     args=("Cyber", image)),
    threading.Thread(target=process_style,
                     args=("Vintage", image))
]

for t in threads:
    t.start()

for t in threads:
    t.join()

thread_time = time.time() - start

print(f"Time = {thread_time:.3f} sec")
print(f"Pictures/sec = {3/thread_time:.2f}")