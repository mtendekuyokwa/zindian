"""Notebooks for Machine Learning > Neural Networks from Scratch > Activations and Loss.

The lessons follow chapters 4 and 5 of Neural Networks from Scratch: the
ReLU and softmax activation functions, categorical cross-entropy loss and
accuracy. The project follows chapter 6: searching for good weights at
random, which works on easy data and shows why the next section needs a
better way.

The book's own example numbers are used where it has them. The spiral data
comes from nb_neurons (made up), and the project adds made-up "vertical"
data, again generated with Python's `random` so the points are the same on
every machine. Numbers that depend on NumPy's random generator are checked
in the notebooks themselves, against a reference computed in the check cell.
"""

import math

from nbkit import HEADER, code, md, write
from nb_neurons import LAYER_CLASS, SPIRAL_SRC

VERTICAL_SRC = '''\
def vertical_data(samples, classes, seed=0):
    """Made-up data: `samples` points in each of `classes` vertical clusters.

    Returns X, an array of shape (samples * classes, 2), and y, the cluster
    (class) each point belongs to. You don't need to understand this function.
    """
    rng = random.Random(seed)
    X, y = [], []
    for c in range(classes):
        for i in range(samples):
            X.append([rng.gauss(0, 0.1) + c / 3, rng.gauss(0, 0.1) + 0.5])
            y.append(c)
    return np.array(X), np.array(y)'''

RELU_CLASS = '''\
class Activation_ReLU:
    def forward(self, inputs):
        self.output = np.maximum(0, inputs)'''

SOFTMAX_CLASS = '''\
class Activation_Softmax:
    def forward(self, inputs):
        exp_values = np.exp(inputs - np.max(inputs, axis=1, keepdims=True))
        self.output = exp_values / np.sum(exp_values, axis=1, keepdims=True)'''

# The book's chapter 5 examples.
SOFTMAX_OUTPUTS = [[0.7, 0.1, 0.2], [0.1, 0.5, 0.4], [0.02, 0.9, 0.08]]
CLASS_TARGETS = [0, 1, 1]


def _softmax(row):
    m = max(row)
    e = [math.exp(v - m) for v in row]
    return [v / sum(e) for v in e]


def _book_loss():
    picked = [row[t] for row, t in zip(SOFTMAX_OUTPUTS, CLASS_TARGETS)]
    return sum(-math.log(p) for p in picked) / len(picked)


# ---------------------------------------------------------------- notebooks


def activation_nb():
    write(
        "activation-functions.ipynb",
        [
            md(HEADER.format(title="Practice: Activation functions")),
            md("""\
Run this cell first. It defines `spiral_data`, which makes the made-up
practice data, and the `Layer_Dense` class from the last section."""),
            code(SPIRAL_SRC + "\n\n\n" + LAYER_CLASS),
            md("""\
## Exercise 1: ReLU in plain Python

The rectified linear activation function, **ReLU**, outputs its input if
it's above 0, and 0 otherwise. Using a `for` loop and `max()`, apply it to
each value in `inputs` and store the results, in order, in the list
`output`."""),
            code("inputs = [0, 2, -1, 3.3, -2.7, 1.1, 2.2, -100]\n\n# Your code here\n"),
            code('# Check\nassert output == [0, 2, 0, 3.3, 0, 1.1, 2.2, 0]\nprint("Correct!", output)'),
            md("""\
## Exercise 2: ReLU in NumPy

`np.maximum(0, values)` compares every value with 0 and keeps the larger,
for a whole array at once. Use it to store the same result in
`output_np`."""),
            code("# Your code here\n"),
            code('# Check\nassert isinstance(output_np, np.ndarray)\nassert np.allclose(output_np, [0, 2, 0, 3.3, 0, 1.1, 2.2, 0])\nprint("Correct!", output_np)'),
            md("""\
## Exercise 3: three more activation functions

Write these three functions, each working on a whole NumPy array:

- `step(x)`: 1 where `x` is above 0, and 0 elsewhere. (Try
  `np.where(condition, value_if_true, value_if_false)`.)
- `linear(x)`: returns `x` unchanged.
- `sigmoid(x)`: `1 / (1 + np.exp(-x))`.

Then plot all three, and ReLU, for `x = np.linspace(-4, 4, 200)`."""),
            code("import matplotlib.pyplot as plt\n\nx = np.linspace(-4, 4, 200)\n\n# Your code here\n"),
            code('# Check\nt = np.array([-2.0, 0.0, 3.0])\nassert list(step(t)) == [0, 0, 1]\nassert np.allclose(linear(t), t)\nassert np.allclose(sigmoid(t), [0.11920292, 0.5, 0.95257413])\nprint("Correct!")'),
            md("""\
## Exercise 4: a pair of ReLU neurons

Write `pair(x, w1, b1, w2, b2)`: the input goes into a neuron with weight
`w1` and bias `b1`, through ReLU, then into a second neuron with weight
`w2` and bias `b2`, through ReLU again. Use `np.maximum`, so it works on a
whole array of `x` values.

The first neuron has `w1 = -1` and `b1 = 0.5`. Find a weight `w2` and a
bias `b2` for the second neuron so that the pair outputs **0** for every
`x` below 0, rises to **1** at `x = 0.5`, and stays at **1** after that.
Store them in `w2` and `b2`. Plot the output to check, as the lesson's
diagram does."""),
            code("# Your code here\n"),
            code('# Check\nxs = np.array([-1.0, -0.2, 0.0, 0.25, 0.5, 0.8, 2.0])\nassert np.allclose(pair(xs, -1, 0.5, 1, 0), np.maximum(0, -xs + 0.5))\nassert np.allclose(pair(xs, -1, 0.5, w2, b2), [0, 0, 0, 0.5, 1, 1, 1])\nprint("Correct!", w2, b2)'),
            md("""\
## Exercise 5: the ReLU class

Write the book's `Activation_ReLU` class. It needs no `__init__`, because
it has no weights: just a `forward(self, inputs)` method that stores
`np.maximum(0, inputs)` in `self.output`.

Then make the spiral data, call `np.random.seed(0)`, create
`dense1 = Layer_Dense(2, 3)` and `activation1 = Activation_ReLU()`, and
pass the data through both. Print the first 5 rows of each output. What
happened to the negative numbers?"""),
            code("# Your code here\n"),
            code('# Check\nnp.random.seed(0)\nref = np.dot(X, 0.01 * np.random.randn(2, 3))\nassert np.allclose(dense1.output, ref)\nassert np.allclose(activation1.output, np.maximum(0, ref))\nassert (activation1.output >= 0).all()\nprint("Correct!")'),
            md("""\
## Exercise 6: no more collapsing

In the last project, two dense layers in a row collapsed into one. Create
`dense2 = Layer_Dense(3, 3)` and pass `activation1.output` through it.
Then build the single collapsed layer from the project,
`W = dense1.weights @ dense2.weights` and
`b = dense1.biases @ dense2.weights + dense2.biases`, and store in
`same` whether `X @ W + b` still matches `dense2.output` (use
`np.allclose`). Why has the answer changed?"""),
            code("# Your code here\n"),
            code('# Check\nassert dense2.output.shape == (300, 3)\nassert np.allclose(dense2.output, activation1.output @ dense2.weights + dense2.biases)\nassert same == False\nprint("Correct!")'),
        ],
    )


def softmax_nb():
    book = [4.8, 1.21, 2.385]
    probs = _softmax(book)
    write(
        "softmax.ipynb",
        [
            md(HEADER.format(title="Practice: Softmax")),
            md("Run this cell first. It sets up the classes and data from the earlier lessons."),
            code(SPIRAL_SRC + "\n\n\n" + LAYER_CLASS + "\n\n\n" + RELU_CLASS),
            md("""\
## Exercise 1: softmax in plain Python

Softmax turns a layer's outputs into probabilities in two steps:
**exponentiate** each value (`math.exp(v)` is *e* to the power `v`), then
**normalise**: divide each by the sum of them all. Do it for
`layer_outputs`, storing the exponentiated values in `exp_values` and the
probabilities in `norm_values`."""),
            code("import math\n\nlayer_outputs = [4.8, 1.21, 2.385]\n\n# Your code here\n"),
            code(f'# Check\nassert len(norm_values) == 3\nassert math.isclose(exp_values[0], math.exp(4.8))\nassert all(math.isclose(a, b) for a, b in zip(norm_values, {[round(p, 12) for p in probs]!r}))\nassert math.isclose(sum(norm_values), 1)\nprint("Correct!", norm_values)'),
            md("""\
## Exercise 2: softmax in NumPy

Do the same with `np.exp` and `np.sum`, in two lines, and store the
probabilities in `probs`. Which class gets the highest probability, and
is it the one with the highest output?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert np.allclose(probs, {[round(p, 12) for p in probs]!r})\nprint("Correct!", probs)'),
            md("""\
## Exercise 3: one sum per sample

For a batch, each **row** needs its own sum. Store the row sums of
`batch` in `row_sums`, with `axis=1` and `keepdims=True`, then divide
`batch` by them, storing the result in `shares`. What shape is
`row_sums`, and why does `keepdims=True` make the division work?"""),
            code("batch = np.array([[4.8, 1.21, 2.385],\n                  [8.9, -1.81, 0.2],\n                  [1.41, 1.051, 0.026]])\n\n# Your code here\n"),
            code('# Check\nassert row_sums.shape == (3, 1)\nassert np.allclose(row_sums.ravel(), [8.395, 7.29, 2.487])\nassert np.allclose(shares.sum(axis=1), 1)\nprint("Correct!")\nprint(row_sums)'),
            md("""\
## Exercise 4: a softmax that can't overflow

Write `softmax(inputs)` for a batch: subtract each row's largest value
(`np.max` with `axis=1, keepdims=True`) before exponentiating, then
normalise each row. Then check it on `[[1, 2, 3]]` and on
`[[1000, 1001, 1002]]`. Why do they give the same answer?"""),
            code("# Your code here\n"),
            code('# Check\nimport warnings\nwith warnings.catch_warnings():\n    warnings.simplefilter("error")\n    big = softmax(np.array([[1000.0, 1001.0, 1002.0]]))\nassert np.allclose(big, [[0.09003057, 0.24472847, 0.66524096]])\nassert np.allclose(softmax(np.array([[1, 2, 3], [0.5, 1, 1.5]])), [[0.09003057, 0.24472847, 0.66524096], [0.18632372, 0.30719589, 0.50648039]])\nprint("Correct!")'),
            md("""\
## Exercise 5: the whole forward pass

Write the book's `Activation_Softmax` class, with a `forward` method that
stores your softmax of `inputs` in `self.output`. Then make the spiral
data, call `np.random.seed(0)`, and build the book's network:
`dense1 = Layer_Dense(2, 3)`, `activation1 = Activation_ReLU()`,
`dense2 = Layer_Dense(3, 3)` and `activation2 = Activation_Softmax()`.
Pass the data through all four, in order, and print the first 5 rows of
`activation2.output`. Why is every number so close to 1/3?"""),
            code("# Your code here\n"),
            code('# Check\nnp.random.seed(0)\nw1 = 0.01 * np.random.randn(2, 3)\nw2 = 0.01 * np.random.randn(3, 3)\nz = np.maximum(0, X @ w1) @ w2\nref = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)\nassert activation2.output.shape == (300, 3)\nassert np.allclose(activation2.output, ref)\nassert np.allclose(activation2.output.sum(axis=1), 1)\nprint("Correct!")'),
            md("""\
## Exercise 6: predictions and confidence

For each sample, store the predicted class (the column with the highest
probability) in `predictions`, and that highest probability, the
network's **confidence**, in `confidence`. Then find the largest
confidence in the whole batch. Is this network sure about anything?"""),
            code("# Your code here\n"),
            code('# Check\nassert np.array_equal(predictions, np.argmax(activation2.output, axis=1))\nassert np.allclose(confidence, np.max(activation2.output, axis=1))\nprint("Correct!", confidence.max())'),
        ],
    )


def loss_nb():
    book_loss = _book_loss()
    write(
        "loss-and-accuracy.ipynb",
        [
            md(HEADER.format(title="Practice: Loss and accuracy")),
            md("Run this cell first. It sets up the classes and data from the earlier lessons, and the book's example outputs."),
            code(
                SPIRAL_SRC + "\n\n\n" + LAYER_CLASS + "\n\n\n" + RELU_CLASS + "\n\n\n" + SOFTMAX_CLASS
                + "\n\n\n# The book's example: softmax outputs for 3 samples, and their true classes.\n"
                + "softmax_outputs = np.array([[0.7, 0.1, 0.2],\n"
                + "                            [0.1, 0.5, 0.4],\n"
                + "                            [0.02, 0.9, 0.08]])\n"
                + "class_targets = np.array([0, 1, 1])"
            ),
            md("""\
## Exercise 1: cross-entropy for one sample

Categorical cross-entropy multiplies the log of each predicted
probability by the matching target value, adds them up, and changes the
sign. Calculate it for `prediction` and the one-hot `target` below, with
`math.log`, writing out all three terms. Store it in `loss`."""),
            code("import math\n\nprediction = [0.7, 0.1, 0.2]\ntarget = [1, 0, 0]\n\n# Your code here\n"),
            code('# Check\nassert math.isclose(loss, -math.log(0.7))\nprint("Correct!", loss)'),
            md("""\
## Exercise 2: the correct class's confidence

For a whole batch, you need the probability each sample gave to its
**true** class. Store them in `correct_confidences`, using
`softmax_outputs[range(len(softmax_outputs)), class_targets]`. Then store
the mean of their negative logs in `average_loss`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert np.allclose(correct_confidences, [0.7, 0.5, 0.9])\nassert np.isclose(average_loss, {book_loss!r})\nprint("Correct!", average_loss)'),
            md("""\
## Exercise 3: one-hot targets

The same targets can be written **one-hot**: one row per sample, with a 1
in the true class's column. Store them that way in `one_hot`, then get
the same correct confidences by multiplying `softmax_outputs` by
`one_hot` and summing each row. Store them in `from_one_hot`."""),
            code("# Your code here\n"),
            code('# Check\nassert np.array_equal(one_hot, [[1, 0, 0], [0, 1, 0], [0, 1, 0]])\nassert np.allclose(from_one_hot, [0.7, 0.5, 0.9])\nprint("Correct!")'),
            md("""\
## Exercise 4: clipping

If the network gives the true class a probability of exactly 0, the loss
is infinite, and so is the mean of the whole batch. Clip `confidences`
with `np.clip(values, 1e-7, 1 - 1e-7)`, store the result in `clipped`,
and store the mean of their negative logs in `safe_loss`."""),
            code("confidences = np.array([1.0, 0.8, 0.0])\n\n# Your code here\n"),
            code('# Check\nassert np.isfinite(safe_loss)\nassert np.isclose(safe_loss, np.mean(-np.log([1 - 1e-7, 0.8, 1e-7])))\nprint("Correct!", safe_loss)'),
            md("""\
## Exercise 5: the loss classes

Write the book's two loss classes:

- `Loss`, with a method `calculate(self, output, y)` that returns the mean
  of `self.forward(output, y)`.
- `Loss_CategoricalCrossentropy(Loss)`, which **inherits** from `Loss`. Its
  `forward(self, y_pred, y_true)` clips `y_pred`, picks out the correct
  confidences (by indexing if `y_true` has 1 dimension, or by multiplying
  and summing if it has 2), and returns their negative logs.

Then create `loss_function = Loss_CategoricalCrossentropy()` and check
that `calculate` gives the same answer for `class_targets` and your
`one_hot`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert isinstance(loss_function, Loss)\nassert np.isclose(loss_function.calculate(softmax_outputs, class_targets), {book_loss!r})\nassert np.isclose(loss_function.calculate(softmax_outputs, one_hot), {book_loss!r})\nassert np.isfinite(loss_function.calculate(np.array([[1.0, 0.0, 0.0]]), np.array([1])))\nprint("Correct!")'),
            md("""\
## Exercise 6: accuracy

Write `accuracy(y_pred, y_true)`: the share of samples whose
highest-probability class is the true one. If `y_true` is one-hot, turn
it into class numbers first with `np.argmax`. Check it on the book's
second example below, where the answer should be 2 out of 3."""),
            code("outputs2 = np.array([[0.7, 0.2, 0.1],\n                     [0.5, 0.1, 0.4],\n                     [0.02, 0.9, 0.08]])\n\n# Your code here\n"),
            code('# Check\nassert np.isclose(accuracy(outputs2, class_targets), 2 / 3)\nassert np.isclose(accuracy(outputs2, one_hot), 2 / 3)\nprint("Correct!")'),
            md("""\
## Exercise 7: measuring the network

Make the spiral data, call `np.random.seed(0)`, and build the network from
the last lesson: `Layer_Dense(2, 3)`, ReLU, `Layer_Dense(3, 3)`, softmax.
Pass the data through it, and store its loss in `spiral_loss` and its
accuracy in `spiral_accuracy`. Compare the loss with `np.log(3)`: why are
they so close?"""),
            code("# Your code here\n"),
            code('# Check\nnp.random.seed(0)\nw1 = 0.01 * np.random.randn(2, 3)\nw2 = 0.01 * np.random.randn(3, 3)\nz = np.maximum(0, X @ w1) @ w2\np = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)\nassert np.isclose(spiral_loss, np.mean(-np.log(p[range(300), y])))\nassert np.isclose(spiral_accuracy, np.mean(p.argmax(axis=1) == y))\nprint("Correct!", spiral_loss, spiral_accuracy)'),
        ],
    )


def project_nb():
    write(
        "searching-for-weights.ipynb",
        [
            md(HEADER.format(title="Project: Searching for weights")),
            md("""\
## The task

Your network can now make predictions and measure how wrong they are.
Training means finding weights that make the loss small. Before learning
the proper way, in the next section, you'll try the two simplest ideas,
from chapter 6 of the book: trying random weights, and making random
changes and keeping the ones that help.

You'll use two made-up datasets: the spirals, and an easier one of three
**vertical** clusters. Run the next cell first. It defines both."""),
            code(
                SPIRAL_SRC.replace("import numpy as np", "import numpy as np\nimport matplotlib.pyplot as plt")
                + "\n\n\n" + VERTICAL_SRC
            ),
            md("""\
## Requirement 1: the network

Put the classes from this section's lessons in the next cell:
`Layer_Dense`, `Activation_ReLU`, `Activation_Softmax`, `Loss` and
`Loss_CategoricalCrossentropy`. Then write a function
`evaluate(dense1, dense2, X, y)` that passes `X` through the two dense
layers, with ReLU after the first and softmax after the second, and
returns the loss and the accuracy."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: the vertical data

Make the data with `X, y = vertical_data(samples=100, classes=3)` and plot
it, coloured by class. Then call `np.random.seed(0)`, create
`dense1 = Layer_Dense(2, 3)` and `dense2 = Layer_Dense(3, 3)`, and print
the loss and accuracy before any search."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: random search

Try 10,000 sets of random weights, exactly like this, so that your numbers
can be compared with the checklist:

1. Call `np.random.seed(0)` and create `dense1` and `dense2` as before.
   Set `lowest_loss = 9999999`.
2. In each of the 10,000 tries, give the layers new weights and biases, in
   this order: `dense1.weights = 0.05 * np.random.randn(2, 3)`,
   `dense1.biases = 0.05 * np.random.randn(1, 3)`, then the same for
   `dense2` with shapes `(3, 3)` and `(1, 3)`.
3. Evaluate the network. If the loss is lower than `lowest_loss`, keep it,
   with its accuracy and a `.copy()` of the weights and biases.
4. After every try, append `lowest_loss` to a list, so you can plot it
   later.

Print the lowest loss you found, and its accuracy."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: random changes

Now start from one set of weights and **change** it a little at a time:

1. Call `np.random.seed(0)`, create fresh `dense1` and `dense2`, and set
   `lowest_loss = 9999999`. Keep a `.copy()` of their weights and biases as
   the best so far.
2. In each of the 10,000 tries, **add** `0.05 * np.random.randn(...)` to
   the weights and biases, in the same order and with the same shapes as
   before.
3. Evaluate. If the loss is lower, keep the changed weights as the new
   best. If it isn't, put the best weights back (as copies).
4. Count how many of the 10,000 changes you kept, and append `lowest_loss`
   to a second list after every try.

Print the lowest loss, its accuracy, and how many changes you kept."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: the spirals

Repeat requirements 3 and 4 on `X, y = spiral_data(samples=100, classes=3)`,
with the same seeds. Turn your code into functions first, so you don't
have to copy it."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: compare

Plot the lowest loss against the try number for all four searches, on one
chart with a legend. Then double-click this cell and write 4 to 6
sentences: which method worked, on which data, and why; what share of the
random changes you kept, and what that says about this way of training;
and why it would be hopeless for a network with millions of weights.

Write here."""),
            md("""\
## Extra credit

- Run the random-changes search on the spirals with a hidden layer of
  **64** neurons, `Layer_Dense(2, 64)` and `Layer_Dense(64, 3)`. How far
  does it get?
- Make a grid of points with `np.meshgrid`, and colour it by your best
  spiral network's predictions, to see the regions it gives each class.
- Try three other seeds. How much do the results change?"""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    activation_nb()
    softmax_nb()
    loss_nb()
    project_nb()


if __name__ == "__main__":
    print(_softmax([4.8, 1.21, 2.385]), _book_loss())
