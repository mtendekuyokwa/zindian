"""Notebooks and practice data for Machine Learning > Deep Learning.

Two made-up datasets, both generated inside the notebooks:

- synthetic crop-leaf images (32x32 RGB): healthy leaves, leaves with dark
  spots, and yellowing leaves. The patterns are simple colour-and-spot rules,
  so a small CNN separates them almost perfectly. Real leaf photos are far
  harder.
- templated market messages in four classes (price enquiry, delivery
  question, complaint, order request), generated from sentence templates with
  slots for crop, market and amount. Again, real messages are messier.

Every number is invented. Training results depend on the library version and
the random seed, so the check cells use ranges rather than exact values.
"""

from nbkit import HEADER, code, md, write

TORCH_IMPORTS = """\
import random

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using", device)"""

LEAF_GEN = '''\
def leaf_image(rng, label, size=32):
    """One synthetic leaf: a coloured square with noise, spots or patches."""
    if label == 0:      # healthy: green
        base = np.array([62, 142, 62], float)
    elif label == 1:    # leaf spot: green with dark brown spots
        base = np.array([66, 138, 66], float)
    else:               # yellowing: yellow-green with pale patches
        base = np.array([172, 176, 72], float)
    img = np.broadcast_to(base, (size, size, 3)).copy()
    img += rng.normal(0, 9, img.shape)
    for yy in range(size):          # slightly lighter rows, like veins
        img[yy, :, :] += 12
    yy_grid, xx_grid = np.mgrid[0:size, 0:size]
    if label == 1:
        for _ in range(rng.integers(6, 13)):
            cy, cx = rng.integers(3, size - 3, 2)
            r = rng.integers(2, 5)
            mask = (yy_grid - cy) ** 2 + (xx_grid - cx) ** 2 <= r * r
            img[mask] = np.array([96, 62, 30], float) + rng.normal(0, 8, (mask.sum(), 3))
    if label == 2:
        for _ in range(rng.integers(3, 7)):
            cy, cx = rng.integers(2, size - 2, 2)
            r = rng.integers(4, 9)
            mask = (yy_grid - cy) ** 2 + (xx_grid - cx) ** 2 <= r * r
            img[mask] = np.array([205, 205, 125], float) + rng.normal(0, 8, (mask.sum(), 3))
    return np.clip(img, 0, 255).astype(np.uint8)


def make_leaf_images(n_per=110, seed=7, size=32):
    """330 shuffled images and labels: 110 per class (0 healthy, 1 spot, 2 yellow)."""
    rng = np.random.default_rng(seed)
    images, labels = [], []
    for label in range(3):
        for _ in range(n_per):
            images.append(leaf_image(rng, label, size))
            labels.append(label)
    images = np.stack(images)
    labels = np.array(labels)
    order = rng.permutation(len(labels))
    return images[order], labels[order]
'''

TEXT_GEN = '''\
CROPS = ["maize", "beans", "groundnuts", "soya", "cassava", "sorghum"]
MARKETS = ["Lilongwe", "Blantyre", "Mzuzu", "Zomba", "Kasungu"]

# 0 = price enquiry, 1 = delivery question, 2 = complaint, 3 = order request
TEMPLATES = {
    0: [
        "How much is {crop} at {market} today?",
        "What is the price of {crop} per kilo?",
        "Please send me today's {crop} price at {market}",
        "Is the {crop} price still {kg} kwacha?",
        "How much does {crop} cost this week?",
    ],
    1: [
        "When will my delivery of {crop} reach {market}?",
        "Has the {kg} kilos of {crop} been delivered?",
        "Please confirm the delivery date for my order",
        "Where is my {crop} delivery now?",
        "When does the lorry bring {crop} to {market}?",
    ],
    2: [
        "I am unhappy with the quality of the {crop} I received",
        "The {crop} arrived wet and mouldy, please help",
        "This is not acceptable, the bags were underweight",
        "I waited three hours and nobody helped me",
        "The driver was rude and the {crop} was damaged",
    ],
    3: [
        "I would like to order {kg} kilos of {crop}",
        "Please book {kg} bags of {crop} for Friday",
        "Can I buy {kg} kilos of {crop} at {market}?",
        "Reserve {kg} kilos of {crop} for me please",
        "I want to place an order for {crop}",
    ],
}

CLASS_NAMES = ["price enquiry", "delivery question", "complaint", "order request"]


def tokenise(text):
    return re.findall(r"[a-z']+", text.lower())


def make_messages(n_per=150, seed=11):
    """600 shuffled messages, their token ids, labels and a vocabulary dict."""
    rng = random.Random(seed)
    rows = []
    for label in range(4):
        for _ in range(n_per):
            text = rng.choice(TEMPLATES[label]).format(
                crop=rng.choice(CROPS),
                market=rng.choice(MARKETS),
                kg=rng.randint(10, 500),
            )
            rows.append((text, label))
    rng.shuffle(rows)
    vocab = {"<pad>": 0, "<unk>": 1}
    for text, _ in rows:
        for word in tokenise(text):
            if word not in vocab:
                vocab[word] = len(vocab)
    encoded = [[vocab.get(word, 1) for word in tokenise(text)] for text, _ in rows]
    labels = np.array([label for _, label in rows])
    return rows, encoded, labels, vocab
'''

IMAGE_NOTE = """\
The practice data is a set of **synthetic crop-leaf images**, made up in this
notebook. Each image is 32 by 32 pixels with red, green and blue channels.
There are three classes, 110 images each:

- **0 healthy**: green, with noise.
- **1 leaf spot**: green, with dark brown spots.
- **2 yellowing**: yellow-green, with pale patches.

The patterns are simple rules, so the data is much easier than real leaf
photos. **Every picture is invented.**"""

TEXT_NOTE = """\
The practice data is a set of **600 made-up market messages**, generated from
sentence templates. Each message belongs to one of four classes:

- **0 price enquiry**: "How much is maize at Kasungu today?"
- **1 delivery question**: "When will my delivery reach Lilongwe?"
- **2 complaint**: "The grain arrived wet and mouldy, please help"
- **3 order request**: "I would like to order 240 kilos of beans"

The templates use a small vocabulary, so the data is easier than real
messages. **Every message is invented.**"""


def _image_setup(n_per=110):
    return (
        TORCH_IMPORTS
        + "\n\nimport matplotlib.pyplot as plt\n\n"
        + LEAF_GEN
        + f"\nimages, labels = make_leaf_images(n_per={n_per})\n"
        + 'print(images.shape, "images;", len(set(labels.tolist())), "classes")\n'
        + "plt.imshow(images[0])\nplt.axis('off')\nplt.show()"
    )


def _text_setup():
    return (
        "import re\n\nimport numpy as np\nimport torch\nimport torch.nn as nn\n\n"
        'device = "cuda" if torch.cuda.is_available() else "cpu"\n'
        'print("Using", device)\n\n'
        + TEXT_GEN
        + '\nrows, encoded, y, vocab = make_messages()\nprint(len(rows), "messages;", len(vocab), "words in the vocabulary")'
    )


# ---------------------------------------------------------------- notebooks


def convolutions_nb():
    write(
        "convolutions.ipynb",
        [
            md(HEADER.format(title="Practice: Convolutions and feature maps")),
            md(IMAGE_NOTE),
            code(_image_setup(n_per=12)),
            md("""\
## Exercise 1: an image is a tensor

Take the first image, `images[0]`. Print its shape. Convert it to a float
tensor in channel-first order, `(channels, height, width)`, divide by 255,
and store it in `x`. A single image has no batch dimension yet.

PyTorch wants `(batch, channels, height, width)`. Add a batch of 1 with
`x.unsqueeze(0)` when you need it. Keep `x` without a batch dimension for
this exercise."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(x.shape) == (3, 32, 32)\nassert x.dtype == torch.float32\nassert 0 <= x.min() <= x.max() <= 1\nprint("Correct!", tuple(x.shape))'),
            md("""\
## Exercise 2: one convolution layer

Create `conv = nn.Conv2d(3, 8, kernel_size=3, padding=1)`. With
`torch.manual_seed(0)` set before it, run the batched image through it and
store the result in `feature_maps`. Print the shape, and the number of
weights and biases in the layer.

Padding 1 keeps the height and width at 32. Without padding, a 3 by 3 kernel\nshrinks a 32 by 32 image to 30 by 30."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(feature_maps.shape) == (1, 8, 32, 32)\nassert conv.weight.shape == (8, 3, 3, 3)\nprint("Correct!", conv.weight.numel() + conv.bias.numel(), "parameters")'),
            md("""\
## Exercise 3: stride and padding

The output size along one side is

`floor((size + 2 * padding - kernel) / stride) + 1`

Create a second convolution, `nn.Conv2d(3, 4, kernel_size=3, stride=2)`
(no padding), run the batched image through it, and store the output in
`strided`. What shape do you get, and does the formula agree?"""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(strided.shape) == (1, 4, 15, 15)\nprint("Correct!", tuple(strided.shape))'),
            md("""\
## Exercise 4: pooling

Apply `nn.MaxPool2d(2)` to `feature_maps` and store the result in `pooled`.
Then compute the mean of each feature map over height and width:
`feature_maps[0].mean(dim=(1, 2))`.

How many numbers describe the whole 32 by 32 image after pooling? After
averaging?"""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(pooled.shape) == (1, 8, 16, 16)\nmeans = feature_maps[0].mean(dim=(1, 2))\nassert tuple(means.shape) == (8,)\nassert torch.isfinite(means).all()\nprint("Correct!", tuple(pooled.shape))'),
            md("""\
## Exercise 5: fewer parameters than a dense layer

Count the parameters in `conv` (Exercise 2). Now count the parameters in a
dense layer that takes the flattened image (`3 * 32 * 32 = 3072` inputs) to
8 outputs: `((3072 + 1) * 8)`.

Why is the convolution so much cheaper? One sentence in a comment."""),
            code("# Your code here\n"),
            code('# Check\nconv_params = conv.weight.numel() + conv.bias.numel()\ndense_params = (3072 + 1) * 8\nassert conv_params < 300\nassert dense_params > 20000\nprint("Correct!", conv_params, "vs", dense_params)'),
        ],
    )


def building_cnn_nb():
    write(
        "building-a-cnn.ipynb",
        [
            md(HEADER.format(title="Practice: Building a convolutional network")),
            md(IMAGE_NOTE),
            code(_image_setup()
                 + '\n\nfor lab in range(3):\n    grid, _ = plt.subplots(1, 4, figsize=(8, 2))\n    picks = np.where(labels == lab)[0][:4]\n    for ax, i in zip(grid, picks):\n        ax.imshow(images[i]); ax.axis("off")\n    plt.show()'),
            md("""\
## Exercise 1: tensors and loaders

The generator returns shuffled images and labels. Convert them to float
tensors in channel-first order, scaled to 0 to 1. Split off the last 90 as a
test set and keep 240 for training. Make a training `DataLoader` with batch
size 32 and shuffling, and a test loader with batch size 64.

Store the test inputs in `X_test` and test labels in `y_test`: you will need
them for the checks."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(X_test.shape) == (90, 3, 32, 32)\nassert len(y_test) == 90\nprint("Correct!", tuple(X_test.shape))'),
            md("""\
## Exercise 2: build the network

Define a small CNN as a class inheriting from `nn.Module`:

- `Conv2d(3, 8, 3, padding=1)`, ReLU, `MaxPool2d(2)`
- `Conv2d(8, 16, 3, padding=1)`, ReLU, `MaxPool2d(2)`
- Flatten, then `Linear(16 * 8 * 8, 3)`

Store it in `model` on the device. Count its parameters. Check the spatial
sizes: 32 → 16 → 8, so the flattened size is `16 * 8 * 8 = 1024`."""),
            code("# Your code here\n"),
            code('# Check\nparams = sum(p.numel() for p in model.parameters())\nassert params == 4467\nlogits = model(X_test[:2].to(device))\nassert tuple(logits.shape) == (2, 3)\nprint("Correct!", params, "parameters")'),
            md("""\
## Exercise 3: train it

Train for 8 epochs with Adam (learning rate 0.001) and cross-entropy loss,
moving each batch to the device. Afterwards, evaluate on the test set and
store the accuracy in `test_acc`.

These made-up images follow simple colour rules, so a high score is expected.
Real leaf photos would be far harder."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.85\nprint("Correct! Test accuracy:", round(test_acc, 3))'),
            md("""\
## Exercise 4: look at prediction shapes

Run the whole test set through the trained model in batches of 32. Store the
predicted labels in `preds` (a NumPy array) and print how many test images
each class was predicted as."""),
            code("# Your code here\n"),
            code('# Check\nassert len(preds) == 90\nassert set(preds.tolist()) <= {0, 1, 2}\nprint("Correct! Predicted counts:", np.bincount(preds, minlength=3).tolist())'),
            md("""\
## Exercise 5: flips should not matter much

Flip every test image left-to-right with `torch.flip(X_test, dims=[3])`,
predict again, and store the accuracy in `flip_acc`. A leaf photographed from
the other side is still a leaf: the class should survive the flip."""),
            code("# Your code here\n"),
            code('# Check\nassert flip_acc > 0.8\nprint("Correct! Flip accuracy:", round(flip_acc, 3))'),
        ],
    )


def transfer_nb():
    write(
        "transfer-learning.ipynb",
        [
            md(HEADER.format(title="Practice: Transfer learning")),
            md(IMAGE_NOTE + """

This notebook uses ResNet-18 from `torchvision`. The checks use **randomly
initialised** weights, so nothing is downloaded. The lesson explains how to
load the pretrained weights in Colab."""),
            code(_image_setup()
                 + "\n\nimport torch.nn.functional as F\nfrom torchvision import models\n"),
            md("""\
## Exercise 1: look inside ResNet-18

Load `models.resnet18(weights=None)`. Set `torch.manual_seed(0)` first so
your randomly initialised backbone is reproducible. List the names of its top-level
children. The last two are usually `avgpool` and `fc`. Build `backbone` as
an `nn.Sequential` of every child except the final fully connected layer:
`nn.Sequential(*list(resnet.children())[:-1])`.

The backbone turns an image into a feature vector. The original `fc` layer
turned the same vector into 1,000 ImageNet class scores."""),
            code("# Your code here\n"),
            code('# Check\nnames = [name for name, _ in resnet.named_children()]\nassert names[-1] == "fc"\nassert len(list(backbone.children())) == len(names) - 1\nprint("Correct! Backbone blocks:", len(list(backbone.children())))'),
            md("""\
## Exercise 2: prepare the images

Convert the first 240 images to training tensors and the last 90 to test
tensors, channel-first and scaled to 0 to 1. Resize both to 64 by 64 with
`F.interpolate(..., size=(64, 64), mode="bilinear", align_corners=False)`.
ResNet was designed for larger images than 32 by 32.

Store the labels as `y_train` and `y_test`."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(X_train64.shape) == (240, 3, 64, 64)\nassert tuple(X_test64.shape) == (90, 3, 64, 64)\nprint("Correct!", tuple(X_train64.shape))'),
            md("""\
## Exercise 3: extract features

Put the backbone and the model in evaluation mode. With `torch.no_grad()`,
run the training images through in batches of 32 and collect the flattened
outputs in `train_features`. Do the same for the test set in
`test_features`.

Evaluation mode matters for layers like batch normalisation, which behave
differently while training."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(train_features.shape) == (240, 512)\nassert tuple(test_features.shape) == (90, 512)\nprint("Correct!", tuple(train_features.shape))'),
            md("""\
## Exercise 4: freeze and train a head

Freeze every backbone parameter (`requires_grad_(False)`). Create
`head = nn.Linear(512, 3)`, train **only the head** for about 60 epochs on
the full training features with Adam (learning rate 0.01), and evaluate on
the test features. Store the accuracy in `test_acc`.

Even with random weights, the features separate these simple colour classes
well. With pretrained weights they would be stronger still."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.8\nfrozen = all(not p.requires_grad for p in backbone.parameters())\nassert frozen\nprint("Correct! Test accuracy:", round(test_acc, 3))'),
            md("""\
## Exercise 5: optional — pretrained weights

In Colab you may replace `weights=None` with
`weights=models.ResNet18_Weights.DEFAULT`. That downloads about 45 MB the
first time. Re-extract the features and retrain the head. Does the accuracy
change on this easy data? Write a sentence in a comment.

Do not worry if the download is not possible where you are: the frozen-head
workflow above is the skill, and it works either way."""),
            code("# Your code here\n"),
        ],
    )


def classify_leaves_project_nb():
    write(
        "classify-leaves.ipynb",
        [
            md(HEADER.format(title="Project: Classify crop disease images")),
            md(IMAGE_NOTE + """

## The task

An extension officer has labelled leaf photos: healthy, leaf spot, yellowing.
Build a small convolutional network, train it, evaluate it honestly, and say
whether it is ready to help farmers. The pictures are made up and follow
simple rules, so a good score here does **not** mean a real system would work
— your write-up must say so."""),
            code(_image_setup()),
            md("""\
## Requirement 1: explore

Print the number of images per class and the mean red, green and blue value
per class. Show one example of each class in a row of three plots.

Which class difference would a model see first: brightness, colour, or spots?"""),
            code("# Your code here\n"),
            code('# Check\nassert images.shape == (330, 32, 32, 3)\nassert np.bincount(labels).tolist() == [110, 110, 110]\nmeans = np.stack([images[labels == c].mean(axis=(0, 1, 2)) for c in range(3)])\nassert means.shape == (3, 3)\nprint("Correct! Mean colours per class:\\n", np.round(means, 0))'),
            md("""\
## Requirement 2: a simple baseline

Before any neural network, try a rule or a simple model. For example, use
the mean red-minus-green value per image with `LogisticRegression` from
scikit-learn on a flattened summary (mean R, G, B per image is enough to
start). Split the data 240 train / 90 test in the shuffled order, fit on the
train part, and report the test accuracy in `baseline_acc`.

How well does colour alone do?"""),
            code("# Your code here\n"),
            code('# Check\nassert baseline_acc > 0.5\nprint("Correct! Baseline accuracy:", round(baseline_acc, 3))'),
            md("""\
## Requirement 3: build and train a CNN

Build a small CNN (two convolution blocks, pooling, then a dense layer to 3
outputs) and train it on the 240 training images for at least 6 epochs.
Evaluate on the test set and store the accuracy in `test_acc`.

While training, add random horizontal flips to each batch with
`torch.flip(batch, dims=[3])` on about half the batches."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc >= baseline_acc and test_acc > 0.85\nprint("Correct! CNN accuracy:", round(test_acc, 3), "vs baseline", round(baseline_acc, 3))'),
            md("""\
## Requirement 4: evaluate honestly

Compute a confusion matrix with scikit-learn (`confusion_matrix`). Store the
misclassified test indices in `errors`. Show up to six of them in a grid with
their true and predicted labels.

If there are no errors, say so — and say why that would not happen on real
field photos."""),
            code("# Your code here\n"),
            code('# Check\nassert len(preds) == 90 and len(y_test) == 90\nassert errors.shape[0] + int((preds == y_test).sum()) == 90\nprint("Correct! Errors:", len(errors), "of 90")'),
            md("""\
## Requirement 5: would it survive the field?

Double-click this cell and write 4 to 6 sentences to the extension officer:
what the model does, how well it scored on this made-up data, why real photos
would be harder (lighting, backgrounds, other diseases, phone cameras), and
what you would collect next.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def embeddings_nb():
    write(
        "embeddings.ipynb",
        [
            md(HEADER.format(title="Practice: Embeddings and word vectors")),
            md(TEXT_NOTE),
            code(_text_setup()),
            md("""\
## Exercise 1: tokens and vocabulary

Print the first three messages with their class names. Count how many times
each word in `vocab` appears across all messages, and print the five most
common words.

How big is the vocabulary, and why is it so small here?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(vocab) > 50\nassert vocab["<pad>"] == 0 and vocab["<unk>"] == 1\nprint("Correct! Vocabulary size:", len(vocab))'),
            md("""\
## Exercise 2: a batch of token ids

Write a helper that takes a list of message indices and returns an
`EmbeddingBag` batch: a flat tensor of token ids, and the offsets where each
message starts. Use offsets `[0, len(first), len(first)+len(second), ...]`
without the final total.

Test it on the first four messages and print the shapes."""),
            code("# Your code here\n"),
            code('# Check\nids, offsets = bag_batch(list(range(4)))\nassert offsets.tolist() == [0, len(encoded[0]), len(encoded[0]) + len(encoded[1]), len(encoded[0]) + len(encoded[1]) + len(encoded[2])]\nprint("Correct!", tuple(ids.shape), offsets.tolist())'),
            md("""\
## Exercise 3: train an EmbeddingBag classifier

Define a model: `nn.EmbeddingBag(len(vocab), 32, mode="mean")` followed by
`nn.Linear(32, 4)`. Train it for about 40 epochs on the first 480 messages
in batches of 32 (shuffle each epoch with a seeded `random.Random`).

Evaluate on the last 120 messages and store the accuracy in `test_acc`."""),
            code("# Your code here\n"),
            code('# Check\nassert len(rows) == 600\nassert test_acc > 0.85\nprint("Correct! Test accuracy:", round(test_acc, 3))'),
            md("""\
## Exercise 4: sentence vectors

Use the trained embedding layer to turn every message into one 32-number
vector (mean mode does this for you). Store the matrix in `sentence_vectors`
with shape `(600, 32)`.

Pick two price-enquiry messages and one complaint. Compute cosine
similarities with `torch.nn.functional.cosine_similarity`. Do the two price
messages sit closer together?"""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(sentence_vectors.shape) == (600, 32)\nassert torch.isfinite(sentence_vectors).all()\nprint("Correct!", tuple(sentence_vectors.shape))'),
            md("""\
## Exercise 5: what did the embeddings learn?

Take the embedding weight matrix (shape: vocabulary by 32). For the word
"price", print its five nearest neighbours by cosine similarity. Do the same
for "delivery".

Words used in similar contexts should end up closer together. Is that true
here? One or two sentences in a comment."""),
            code("# Your code here\n"),
            code('# Check\nweights = model.emb.weight.detach()\nassert tuple(weights.shape) == (len(vocab), 32)\nprint("Correct! Embedding table:", tuple(weights.shape))'),
        ],
    )


def sequence_models_nb():
    write(
        "sequence-models.ipynb",
        [
            md(HEADER.format(title="Practice: Sequence models")),
            md("""\
The practice data is a set of **made-up price series**. Each series has 24
daily readings. There are three patterns, 150 series each:

- **0 rising**: a steady upward trend.
- **1 falling**: a steady downward trend.
- **2 flat**: no trend, just noise.

Every number is invented. The task is to classify the pattern from the order
of the readings."""),
            code(TORCH_IMPORTS + """

import matplotlib.pyplot as plt


def make_trends(n_per=150, seed=3, length=24):
    rng = np.random.default_rng(seed)
    series, labels = [], []
    steps = np.arange(length)
    for label in range(3):
        for _ in range(n_per):
            if label == 0:
                base = 0.12 * steps
            elif label == 1:
                base = -0.12 * steps
            else:
                base = np.zeros(length)
            series.append(base + rng.normal(0, 0.7, length))
            labels.append(label)
    series = np.array(series, dtype=np.float32)
    labels = np.array(labels)
    order = rng.permutation(len(labels))
    return series[order], labels[order]


series, y = make_trends()
print(series.shape, "series of length", series.shape[1])
for lab in range(3):
    plt.plot(series[y == lab][0], label=f"class {lab}")
plt.legend(); plt.xlabel("day"); plt.ylabel("price reading"); plt.show()"""),
            md("""\
## Exercise 1: shape the data for a sequence model

Split the 450 series into 360 training and 90 test sets, keeping the shuffled
order. Turn them into tensors with shape `(360, 24, 1)` and `(90, 24, 1)`:
batch, time steps, then one feature per step. Labels stay shape `(360,)` and
`(90,)`.

Also make a training `DataLoader` with batch size 32 and shuffling."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(X_train.shape) == (360, 24, 1)\nassert tuple(X_test.shape) == (90, 24, 1)\nprint("Correct!", tuple(X_train.shape))'),
            md("""\
## Exercise 2: a simple baseline

Summarise each series with four numbers: first reading, last reading, mean,
and last minus first. Fit a scikit-learn `LogisticRegression` on the training
summaries and evaluate on the test summaries. Store the accuracy in
`baseline_acc`.

On this data the baseline is strong, because the classes differ by trend.
The point of the exercise is to have a number to beat."""),
            code("# Your code here\n"),
            code('# Check\nassert baseline_acc > 0.8\nprint("Correct! Baseline accuracy:", round(baseline_acc, 3))'),
            md("""\
## Exercise 3: an LSTM classifier

Build a model with `nn.LSTM(1, 32, batch_first=True)` and a dense layer from
the **last** hidden output to 3 classes. Train for about 12 epochs with Adam
(learning rate 0.01). Evaluate on the test set and store the accuracy in
`test_acc`."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.85\nprint("Correct! LSTM accuracy:", round(test_acc, 3))'),
            md("""\
## Exercise 4: hidden states

Run one test batch (8 series) through the LSTM without the dense layer and
capture the hidden state `h_n`. Print its shape. Hidden size 32 means one
layer with 32 numbers per series summarising everything seen so far.

Also print the full output shape `(batch, time, hidden)` and confirm `out`
has one vector per time step, not per series."""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(h_n.shape) == (1, 8, 32)\nassert tuple(out.shape) == (8, 24, 32)\nprint("Correct!", tuple(out.shape), tuple(h_n.shape))'),
            md("""\
## Exercise 5: when does order matter?

Write three sentences in a comment: name a case from the messages data where
word order changes the meaning ("man bites dog" versus "dog bites man"), and
say whether the EmbeddingBag model from the last lesson could tell those
apart. Why not?"""),
            code("# Your code here\n"),
        ],
    )


def attention_nb():
    write(
        "attention.ipynb",
        [
            md(HEADER.format(title="Practice: Attention and transformers")),
            md(TEXT_NOTE + """

For this lesson the word order in each message is shuffled. A model that only
averages words still works, but now position carries no information — so any
gain must come from **choosing which words to emphasise**. That choice is
attention."""),
            code(_text_setup()),
            md("""\
## Exercise 1: padded batches and masks

Write `pad_batch(idxs)` that:

1. shuffles each message's token ids with `random.Random(i)`,
2. pads all messages in the batch to the longest length with `<pad>` (id 0),
3. returns the padded tensor `x` and a boolean `mask` that is `True` on real
   tokens and `False` on padding.

Test it on four messages and print both shapes."""),
            code("# Your code here\n"),
            code('# Check\nx, mask, _ = pad_batch(list(range(4)))\nassert x.shape == mask.shape\nassert tuple(x.shape)[0] == 4\nassert bool((x[~mask] == 0).all())\nprint("Correct!", tuple(x.shape))'),
            md("""\
## Exercise 2: attention pooling

Build a model:

- `nn.Embedding(len(vocab), 32, padding_idx=0)`
- a linear layer scoring each token vector to one number
- set scores at padded positions to a very negative number, then `softmax`
  over words to get attention weights
- weighted sum of token vectors, then `nn.Linear(32, 4)`

Train for about 30 epochs on the first 480 messages. Evaluate on the last
120 messages **in one batch** (one `pad_batch` call with all 120 indices) and
store the accuracy in `test_acc`. Also store that batch's attention weights
in `weights`."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.85\nassert tuple(weights.shape)[0] == 120\nassert torch.allclose(weights.sum(dim=1), torch.ones(120), atol=1e-4)\nprint("Correct! Test accuracy:", round(test_acc, 3))'),
            md("""\
## Exercise 3: read the attention

For the first three test messages, find the word with the highest attention
weight and print the word beside the message text. (You will need the shuffled
order from `pad_batch`: rebuild the same batch with the same indices so the
orders match.)

Does the model attend to words like "price", "delivery" or "unhappy"?"""),
            code("# Your code here\n"),
            code('# Check\nassert tuple(weights.shape)[1] >= 3\nprint("Correct! Longest test message has", weights.shape[1], "positions")'),
            md("""\
## Exercise 4: uniform attention is mean pooling

Replace the softmax weights with uniform weights over real tokens (attention
that emphasises nothing). Train briefly and compare accuracies in a comment.

When would learned attention beat a plain average? Think about a long message
with one important word buried in polite filler."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.8\nprint("Correct! Attention test accuracy:", round(test_acc, 3))'),
        ],
    )


def classify_messages_project_nb():
    write(
        "classify-messages.ipynb",
        [
            md(HEADER.format(title="Project: Classify market messages")),
            md(TEXT_NOTE + """

## The task

A market office receives hundreds of short messages a day: price enquiries,
delivery questions, complaints and orders. Staff must read every one to route
it. Build a classifier that sorts the messages, evaluate it honestly, and say
how it should be used — a sorting aid for staff, not an automatic reply
machine."""),
            code(_text_setup()),
            md("""\
## Requirement 1: explore

Print the class counts, three example messages per class, the vocabulary
size, and the ten most common words overall.

Which words would you guess give the class away?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(rows) == 600\ncounts = np.bincount(y, minlength=4)\nassert counts.tolist() == [150, 150, 150, 150]\nprint("Correct! Class counts:", counts.tolist())'),
            md("""\
## Requirement 2: a TF-IDF baseline

Build document features with `TfidfVectorizer` from scikit-learn (fit it on
the training messages only: the first 480 in shuffled order). Fit a
`LogisticRegression` and evaluate on the last 120. Store the accuracy in
`baseline_acc`."""),
            code("# Your code here\n"),
            code('# Check\nassert baseline_acc > 0.8\nprint("Correct! TF-IDF baseline accuracy:", round(baseline_acc, 3))'),
            md("""\
## Requirement 3: an EmbeddingBag classifier

Build an `nn.EmbeddingBag` classifier (embedding size 32, mean mode, dense
layer to 4 classes). Train for about 40 epochs on the same 480 messages and
evaluate on the same 120 test messages. Store the accuracy in `test_acc` and
the test predictions in `preds`."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.8\nassert len(preds) == 120\nprint("Correct! EmbeddingBag accuracy:", round(test_acc, 3))'),
            md("""\
## Requirement 4: compare and inspect errors

Print a confusion matrix for the EmbeddingBag model. Store the test indices
it got wrong in `errors` and print those messages with their true and
predicted classes.

Which two classes are most often confused on this data, and why?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(errors) + int((preds == y[480:]).sum()) == 120\nprint("Correct! Errors:", len(errors), "of 120")'),
            md("""\
## Requirement 5: recommend

Double-click this cell and write 4 to 6 sentences to the market office: what
the classifier does, how well it scored on this made-up data, why real
messages (typos, Chichewa mixed in, new topics) would be harder, which class
of error matters most, and how staff should use the output.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    convolutions_nb()
    building_cnn_nb()
    transfer_nb()
    classify_leaves_project_nb()
    embeddings_nb()
    sequence_models_nb()
    attention_nb()
    classify_messages_project_nb()


if __name__ == "__main__":
    build()
