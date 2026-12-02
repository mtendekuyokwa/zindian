"""Notebooks for Machine Learning > PyTorch Basics.

Two lessons and two projects have practice notebooks: tensors, autograd, the
training loop, the first network and the classifier project. The spiral data
is the same made-up data as the NumPy section, imported from nb_neurons.
"""

from nbkit import HEADER, code, md, write
from nb_neurons import SPIRAL_SRC

TORCH_SETUP = '''\
import numpy as np
import torch

torch.manual_seed(0)
np.random.seed(0)
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using", device)'''


def tensors_nb():
    write(
        "pytorch-tensors.ipynb",
        [
            md(HEADER.format(title="Practice: Tensors")),
            md("Run this cell first. It imports PyTorch and picks a device."),
            code(TORCH_SETUP),
            md("""\
## Exercise 1: create tensors

Create these three tensors and store them in `a`, `b` and `c`:

- `a`: the list `[[1, 2], [3, 4]]`, as floats
- `b`: two rows and three columns of zeros
- `c`: the even numbers from 0 up to and including 8

Print each one, then print its shape and dtype."""),
            code("# Your code here\n"),
            code('# Check\nassert a.shape == (2, 2) and a.dtype == torch.float32\nassert b.shape == (2, 3) and torch.equal(b, torch.zeros(2, 3))\nassert torch.equal(c, torch.tensor([0, 2, 4, 6, 8]))\nprint("Correct!")'),
            md("""\
## Exercise 2: NumPy and PyTorch

Make a NumPy array `arr = np.array([1.0, 2.0, 3.0])`. Turn it into a tensor
two ways: with `torch.from_numpy` in `shared`, and with `torch.tensor` in
`copied`. Change `arr[0]` to 99, then print both tensors. Which one changed?
Explain the difference in a comment."""),
            code("# Your code here\n"),
            code('# Check\nassert torch.equal(shared, torch.tensor([99.0, 2.0, 3.0]))\nassert torch.equal(copied, torch.tensor([1.0, 2.0, 3.0]))\nprint("Correct! shared memory and a copy behave differently.")'),
            md("""\
## Exercise 3: matrix multiplication

Make `X` with shape `(300, 2)` from `torch.randn`, and `W` with shape
`(2, 3)`. Store `X @ W` in `Z`, and add a bias of shape `(1, 3)` to it in
`Zb`. Print the shape of each result."""),
            code("# Your code here\n"),
            code('# Check\nassert Z.shape == (300, 3)\nassert Zb.shape == (300, 3)\nassert torch.allclose(Zb, Z + torch.zeros(1, 3))\nprint("Correct!")'),
            md("""\
## Exercise 4: move to a device

Move `Z` to the device chosen in the first cell, storing the result in
`Z_device`. Print `Z_device.device` and `Z.device`. If you are on a CPU they
will be the same; on a GPU they will differ."""),
            code("# Your code here\n"),
            code('# Check\nassert Z_device.device.type == torch.device(device).type\nprint("Correct!", Z_device.device)'),
            md("""\
## Exercise 5: translate from NumPy

Without running NumPy, translate these operations into PyTorch and store the
results in `total`, `means` and `reshaped`:

- the sum of every entry in `Z`
- the mean of each **column** of `Z` (one value per column)
- `Z` reshaped to `(100, 6)`

The last one only works because 300 × 3 = 100 × 6."""),
            code("# Your code here\n"),
            code('# Check\nassert torch.isclose(total, Z.sum())\nassert means.shape == (3,)\nassert torch.allclose(means, Z.mean(dim=0))\nassert reshaped.shape == (100, 6)\nprint("Correct!")'),
        ],
    )


def autograd_nb():
    write(
        "pytorch-autograd.ipynb",
        [
            md(HEADER.format(title="Practice: Autograd")),
            md("Run this cell first."),
            code(TORCH_SETUP),
            md("""\
## Exercise 1: one variable

Make `x = torch.tensor(3.0, requires_grad=True)`, set `y = x ** 2`, and call
`y.backward()`. Store the gradient in `grad_x` and print it. It should be 6."""),
            code("# Your code here\n"),
            code('# Check\nassert torch.isclose(grad_x, torch.tensor(6.0))\nprint("Correct!", grad_x)'),
            md("""\
## Exercise 2: a straight line

Using `x = torch.tensor([1.0, 2.0, 3.0])`, `y = torch.tensor([3.0, 5.0, 7.0])`
and parameters `w = torch.tensor(1.0, requires_grad=True)` and
`b = torch.tensor(0.0, requires_grad=True)`:

1. Compute `prediction = w * x + b`.
2. Compute the mean squared error in `loss`.
3. Call `loss.backward()`.
4. Store `w.grad` and `b.grad` in `grad_w` and `grad_b`.

The expected values are `−13.3333` and `−6.0`."""),
            code("# Your code here\n"),
            code('# Check\nassert torch.isclose(grad_w, torch.tensor(-40 / 3), atol=1e-5)\nassert torch.isclose(grad_b, torch.tensor(-6.0), atol=1e-5)\nprint("Correct!", grad_w, grad_b)'),
            md("""\
## Exercise 3: gradients accumulate

Run the backward pass a second time **without** clearing the gradients.
Print `w.grad`. It should be twice the previous value. Then clear it with
`w.grad.zero_()` and print again. Explain in a comment why a training loop
must clear gradients before every backward pass."""),
            code("# Your code here\n"),
            code('# Check\nassert torch.isclose(w.grad, torch.tensor(0.0))\nprint("Correct! Gradients were accumulated, then cleared.")'),
            md("""\
## Exercise 4: turning tracking off

Make a tensor `t = torch.tensor([1.0, 2.0], requires_grad=True)`. Inside a
`with torch.no_grad():` block, compute `s = (t * 2).sum()` and store
`s.requires_grad` in `tracked_inside`. Outside the block, compute the same
and store its `requires_grad` in `tracked_outside`."""),
            code("# Your code here\n"),
            code('# Check\nassert tracked_inside == False\nassert tracked_outside == True\nprint("Correct!")'),
        ],
    )


def training_loop_nb():
    write(
        "pytorch-training-loop.ipynb",
        [
            md(HEADER.format(title="Practice: The training loop")),
            md("""\
Run this cell first. It defines the spiral data, imports PyTorch, and fixes
the random seeds so that your numbers are comparable between runs."""),
            code(SPIRAL_SRC + "\n\n\n" + TORCH_SETUP + "\n\n\nX_raw, y_raw = spiral_data(samples=100, classes=3)\nX = torch.tensor(X_raw, dtype=torch.float32)\ny = torch.tensor(y_raw, dtype=torch.long)"),
            md("""\
## Exercise 1: datasets and loaders

Shuffle the indices with a seeded `torch.Generator`, split 80/20, and wrap
both parts in `TensorDataset`. Store them in `train_set` and `val_set`.
Then make `train_loader` with batch size 32 and shuffling, and `val_loader`
with batch size 256 and no shuffling.

Print the length of each dataset and the number of batches in each loader."""),
            code("from torch.utils.data import DataLoader, TensorDataset, random_split\n\n# Your code here\n"),
            code('# Check\nassert len(train_set) + len(val_set) == 300\nassert len(train_loader) == 8\nassert len(val_loader) == 1\nprint("Correct!", len(train_loader), len(val_loader))'),
            md("""\
## Exercise 2: the model

Build a `2 → 64 → 3` model with `nn.Sequential`, and store it in `model`.
Use `CrossEntropyLoss` in `loss_fn` and `Adam` with learning rate `0.01` in
`optimizer`. Print the parameter count."""),
            code("from torch import nn\n\n# Your code here\n"),
            code('# Check\nassert sum(p.numel() for p in model.parameters()) == 387\nassert isinstance(loss_fn, nn.CrossEntropyLoss)\nprint("Correct!")'),
            md("""\
## Exercise 3: the validation pass

Write `evaluate(model, loader)` that returns the average loss and the
accuracy. It must call `model.eval()`, use `torch.no_grad()`, and weight each
batch's loss by the number of samples in the batch."""),
            code("# Your code here\n"),
            code('# Check\nval_loss, val_acc = evaluate(model, val_loader)\nassert 0 <= val_loss < 10\nassert 0 <= val_acc <= 1\nprint("Correct!", val_loss, val_acc)'),
            md("""\
## Exercise 4: the loop

Train for 50 epochs. After each epoch, evaluate on the validation set and
store the losses and accuracies in `train_losses`, `val_losses`,
`train_accuracies` and `val_accuracies`. Print every 10 epochs.

Then plot training and validation loss on one chart, and accuracy on another."""),
            code("import matplotlib.pyplot as plt\n\n# Your code here\n"),
            code('# Check\nassert len(train_losses) == len(val_losses) == 50\nassert min(val_losses) < 0.5\nassert max(val_accuracies) > 0.85\nprint("Correct!", max(val_accuracies))'),
        ],
    )


PROJECT_FIRST = SPIRAL_SRC + "\n\n\n" + TORCH_SETUP + "\n\n\nX_raw, y_raw = spiral_data(samples=100, classes=3)"


def first_network_nb():
    write(
        "first-pytorch-network.ipynb",
        [
            md(HEADER.format(title="Project: Your first PyTorch network")),
            md("""\
## The task

Rebuild the spiral network in PyTorch and train it with full-batch gradient
descent. Run this cell first; it defines the made-up data and imports
PyTorch."""),
            code(PROJECT_FIRST),
            md("""\
## Requirement 1: make tensors

Convert `X_raw` to `float32` and `y_raw` to `long`. Store them in `X` and
`y`, and print their shapes and dtypes. Why does `CrossEntropyLoss` need
`long` targets?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: build the model

Build a `2 → 64 → 3` model with `nn.Linear` and `nn.ReLU`, either as a class
or with `nn.Sequential`. Print the number of trainable parameters. The
checklist expects 387."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: one step

Use `nn.CrossEntropyLoss` and `torch.optim.SGD(lr=0.1)`. Take one training
step and print the loss before and after. It should fall a little. If it
does not, check the order of the five calls."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: train

Train for 10,000 full-batch epochs. Record the loss and accuracy after every
epoch, and print them every 1,000 epochs. The checklist expects accuracy above
90% and a final loss below 0.3."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: plot

Plot loss and accuracy against epoch. Compare the shape with the NumPy
network's curves from the previous section."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: compare

Write 4 to 6 sentences comparing the PyTorch model with the NumPy one: which
was easier to write, which was easier to debug, and which ran faster. Use
`%%time` if you want a number."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def classifier_nb():
    write(
        "pytorch-classifier.ipynb",
        [
            md(HEADER.format(title="Project: Train a classifier")),
            md("""\
## The task

Train a small PyTorch classifier with a proper training loop: two
`DataLoader`s, a validation pass after every epoch, best-epoch checkpointing
and early stopping.

Run this cell first; it defines the made-up spiral data and imports PyTorch."""),
            code(PROJECT_FIRST),
            md("""\
## Requirement 1: split the data

Shuffle the indices with a seeded generator, split 80/20, and wrap each part
in a `TensorDataset`. Check the class counts in both parts. They should be
roughly equal, but not necessarily exactly equal."""),
            code("from torch.utils.data import DataLoader, TensorDataset, random_split\n\n# Your code here\n"),
            md("""\
## Requirement 2: the loaders

Make a training loader with `batch_size=32, shuffle=True` and a validation
loader with `batch_size=256, shuffle=False`. Print the number of batches in
each."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: the model

Build `2 → 64 → 64 → 3` with ReLU after each hidden layer. Print the
parameter count."""),
            code("from torch import nn\n\n# Your code here\n"),
            md("""\
## Requirement 4: the loop

Train for up to 100 epochs with `Adam(lr=0.01)` and `CrossEntropyLoss`.
After each epoch, evaluate on the validation set and record both losses and
accuracies. Keep a deep copy of the state dict whenever validation loss
improves. Stop early if it has not improved for 15 epochs."""),
            code("import copy\n\n# Your code here\n"),
            md("""\
## Requirement 5: restore and save

Restore the best weights with `model.load_state_dict(best_weights)`. Save
them with `torch.save`. Rebuild the model in a fresh cell, load the state
dict, and check that it gives the same predictions on the validation set."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: plot

Plot training and validation loss on one chart, and accuracy on another.
Mark the best epoch. Write 3 to 5 sentences: where does overfitting start,
and what would you change next?"""),
            code("import matplotlib.pyplot as plt\n\n# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Runtime → Restart session and run all** and check
everything still works from top to bottom."""),
        ],
    )


def build():
    tensors_nb()
    autograd_nb()
    training_loop_nb()
    first_network_nb()
    classifier_nb()


if __name__ == "__main__":
    build()
