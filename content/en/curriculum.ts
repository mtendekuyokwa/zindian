// The curriculum, in order. This file is the single source of truth for
// titles, descriptions and ordering — the .mdx files only hold lesson bodies.
//
// A lesson's body lives at:
//   content/en/<path slug>/<course slug>/<section slug>/<lesson slug>.mdx
//
// The build fails if a listed lesson has no .mdx file, if an .mdx file is not
// listed here, or if two lessons share a slug. See CONTRIBUTING.md.

export type LessonType = "lesson" | "project";

export interface Lesson {
  /** Unique across the whole site. Becomes the URL: /lessons/<slug> */
  slug: string;
  title: string;
  /** One sentence, shown on course pages and in search results. */
  description: string;
  type: LessonType;
  /** Optional starter notebook in public/notebooks/ */
  notebook?: string;
}

export interface Section {
  slug: string;
  title: string;
  description: string;
  /** Empty means "coming soon". */
  lessons: Lesson[];
}

export interface Course {
  slug: string;
  title: string;
  description: string;
  sections: Section[];
}

export interface LearningPath {
  slug: string;
  title: string;
  description: string;
  courses: Course[];
}

export const curriculum: LearningPath[] = [
  {
    slug: "foundations",
    title: "Foundations",
    description:
      "Learn how this course works, write your first Python, handle real data and build the maths intuition that machine learning rests on.",
    courses: [
      {
        slug: "getting-started",
        title: "Getting Started",
        description:
          "How the course works, how to learn well, how to ask for help, and why AI matters for Malawi.",
        sections: [
          {
            slug: "introduction",
            title: "Introduction",
            description:
              "Read these before anything else. They will save you hours later.",
            lessons: [
              {
                slug: "how-this-course-works",
                title: "How this course works",
                description:
                  "Paths, courses, sections, lessons and projects, and how to move through them.",
                type: "lesson",
              },
              {
                slug: "motivation-and-mindset",
                title: "Motivation and mindset",
                description:
                  "How learning actually happens, and what to do when you get stuck.",
                type: "lesson",
              },
              {
                slug: "asking-for-help",
                title: "Asking for help",
                description:
                  "How to ask a question that someone can actually answer.",
                type: "lesson",
              },
              {
                slug: "why-ai-matters",
                title: "Why AI matters here",
                description:
                  "What AI and machine learning are, and why African and Malawian voices need to build them.",
                type: "lesson",
              },
              {
                slug: "project-your-learning-setup",
                title: "Project: Your learning setup",
                description:
                  "Create your accounts, open your first notebook and write down your learning plan.",
                type: "project",
                notebook: "learning-setup.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "python",
        title: "Python Basics",
        description:
          "The programming language used across data science and machine learning, taught from zero.",
        sections: [
          {
            slug: "python-fundamentals",
            title: "Python Fundamentals",
            description:
              "Values, decisions, repetition and collections — enough Python to analyse a small dataset.",
            lessons: [
              {
                slug: "your-first-notebook",
                title: "Your first notebook",
                description:
                  "Open Google Colab, run code cells and write notes alongside your code.",
                type: "lesson",
                notebook: "your-first-notebook.ipynb",
              },
              {
                slug: "variables-and-types",
                title: "Variables, types and operators",
                description:
                  "Store values with names, tell numbers from text, and do arithmetic.",
                type: "lesson",
                notebook: "variables-and-types.ipynb",
              },
              {
                slug: "control-flow",
                title: "Making decisions and repeating work",
                description:
                  "Use if, elif and else to choose, and for loops to repeat.",
                type: "lesson",
                notebook: "control-flow.ipynb",
              },
              {
                slug: "lists-dicts-functions",
                title: "Lists, dictionaries and functions",
                description:
                  "Keep many values together, look them up by name, and package code you reuse.",
                type: "lesson",
                notebook: "lists-dicts-functions.ipynb",
              },
              {
                slug: "project-malawi-market-prices",
                title: "Project: Malawi market prices",
                description:
                  "Use plain Python to summarise a year of crop prices from five Malawian markets.",
                type: "project",
                notebook: "malawi-market-prices.ipynb",
              },
            ],
          },
          {
            slug: "files-and-libraries",
            title: "Files and Libraries",
            description:
              "Reading files, importing libraries, and writing code that does not fall over on messy input.",
            lessons: [
              {
                slug: "importing-libraries",
                title: "Using libraries",
                description:
                  "Import code other people have written, from Python's standard library and beyond.",
                type: "lesson",
                notebook: "importing-libraries.ipynb",
              },
              {
                slug: "reading-and-writing-files",
                title: "Reading and writing files",
                description:
                  "Open text and CSV files, read them line by line, and save your results.",
                type: "lesson",
                notebook: "reading-and-writing-files.ipynb",
              },
              {
                slug: "errors-and-messy-data",
                title: "Errors and messy data",
                description:
                  "Read error messages calmly, handle failures with try and except, and clean up values typed by humans.",
                type: "lesson",
                notebook: "errors-and-messy-data.ipynb",
              },
              {
                slug: "project-rainfall-records",
                title: "Project: Cleaning rainfall records",
                description:
                  "Clean a messy season of rainfall data from five weather stations, summarise it and save it.",
                type: "project",
                notebook: "rainfall-records.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "working-with-data",
        title: "Working with Data",
        description:
          "NumPy, pandas and charts: the everyday tools of a data scientist.",
        sections: [
          {
            slug: "numpy",
            title: "NumPy",
            description: "Fast arrays of numbers, and why ML libraries are built on them.",
            lessons: [
              {
                slug: "numpy-arrays",
                title: "NumPy arrays",
                description:
                  "Create arrays, check their shape and type, and do arithmetic on every value at once.",
                type: "lesson",
                notebook: "numpy-arrays.ipynb",
              },
              {
                slug: "indexing-and-filtering-arrays",
                title: "Indexing and filtering arrays",
                description:
                  "Pick out rows, columns and blocks of a table, and filter it with true/false masks.",
                type: "lesson",
                notebook: "indexing-and-filtering-arrays.ipynb",
              },
              {
                slug: "array-maths-and-axes",
                title: "Array maths and axes",
                description:
                  "Summarise along rows or columns, and let NumPy stretch smaller arrays to fit bigger ones.",
                type: "lesson",
                notebook: "array-maths-and-axes.ipynb",
              },
              {
                slug: "project-leaf-images",
                title: "Project: Leaves as arrays",
                description:
                  "Treat photos of leaves as grids of numbers: crop, brighten and mask them to score disease.",
                type: "project",
                notebook: "leaf-images.ipynb",
              },
            ],
          },
          {
            slug: "pandas",
            title: "pandas",
            description: "Tables of data: loading, cleaning, filtering, grouping and joining.",
            lessons: [
              {
                slug: "dataframes-and-series",
                title: "DataFrames and Series",
                description:
                  "Load a CSV file into a table, look around it, and pick out the columns, rows and values you need.",
                type: "lesson",
                notebook: "dataframes-and-series.ipynb",
              },
              {
                slug: "cleaning-data-with-pandas",
                title: "Cleaning data with pandas",
                description:
                  "Fix messy text, numbers, dates and missing values a whole column at a time, then filter and sort.",
                type: "lesson",
                notebook: "cleaning-data-with-pandas.ipynb",
              },
              {
                slug: "grouping-and-joining",
                title: "Grouping and joining",
                description:
                  "Summarise each group with groupby and pivot tables, and combine two tables with merge.",
                type: "lesson",
                notebook: "grouping-and-joining.ipynb",
              },
              {
                slug: "project-farm-survey",
                title: "Project: A farm survey",
                description:
                  "Clean a messy survey of maize harvests, join it to rainfall, and find out what goes with bigger yields.",
                type: "project",
                notebook: "farm-survey.ipynb",
              },
            ],
          },
          {
            slug: "visualising-data",
            title: "Visualising Data",
            description: "Charts that help you understand a dataset before you model it.",
            lessons: [
              {
                slug: "your-first-charts",
                title: "Your first charts",
                description:
                  "Draw line, bar, histogram and scatter charts with matplotlib, and match each to the question it answers.",
                type: "lesson",
                notebook: "your-first-charts.ipynb",
              },
              {
                slug: "distributions-and-relationships",
                title: "Distributions and relationships",
                description:
                  "See the shape of a column, compare groups with box plots, and measure how two columns move together.",
                type: "lesson",
                notebook: "distributions-and-relationships.ipynb",
              },
              {
                slug: "clear-and-honest-charts",
                title: "Clear and honest charts",
                description:
                  "Make charts that say one thing clearly, and avoid the tricks that make charts mislead.",
                type: "lesson",
                notebook: "clear-and-honest-charts.ipynb",
              },
              {
                slug: "project-exploring-the-farm-survey",
                title: "Project: Exploring the farm survey",
                description:
                  "Explore the clean farm survey with charts, and report what someone predicting yields should know.",
                type: "project",
                notebook: "exploring-the-farm-survey.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "maths-for-ml",
        title: "Maths Intuition for ML",
        description:
          "Just enough maths, built up with pictures and code rather than proofs.",
        sections: [
          {
            slug: "vectors-and-matrices",
            title: "Vectors and Matrices",
            description: "How a model sees data: as lists and grids of numbers.",
            lessons: [
              {
                slug: "vectors",
                title: "Vectors",
                description:
                  "See each row of data as a vector: add and scale vectors, and measure how far apart two rows are.",
                type: "lesson",
                notebook: "vectors.ipynb",
              },
              {
                slug: "the-dot-product",
                title: "The dot product",
                description:
                  "Multiply and add: the one calculation behind every linear model and every neuron.",
                type: "lesson",
                notebook: "the-dot-product.ipynb",
              },
              {
                slug: "matrices",
                title: "Matrices",
                description:
                  "Treat a whole dataset as a matrix, and make every prediction at once with matrix multiplication.",
                type: "lesson",
                notebook: "matrices.ipynb",
              },
              {
                slug: "project-predicting-yields-by-hand",
                title: "Project: Predicting yields by hand",
                description:
                  "Build a linear model from vectors and matrices, tune it by hand, then let NumPy find the best weights.",
                type: "project",
                notebook: "predicting-yields-by-hand.ipynb",
              },
            ],
          },
          {
            slug: "derivatives-and-gradients",
            title: "Derivatives and Gradients",
            description: "How a model knows which way to adjust itself.",
            lessons: [
              {
                slug: "slopes-and-derivatives",
                title: "Slopes and derivatives",
                description:
                  "Measure how much an output changes when an input changes, with a tiny step and with a few simple rules.",
                type: "lesson",
                notebook: "slopes-and-derivatives.ipynb",
              },
              {
                slug: "gradients-and-the-chain-rule",
                title: "Gradients and the chain rule",
                description:
                  "Handle many inputs with partial derivatives, and functions inside functions with the chain rule.",
                type: "lesson",
                notebook: "gradients-and-the-chain-rule.ipynb",
              },
              {
                slug: "gradient-descent",
                title: "Gradient descent",
                description:
                  "Turn a loss and its gradient into a model that improves itself, one small step at a time.",
                type: "lesson",
                notebook: "gradient-descent.ipynb",
              },
              {
                slug: "project-training-by-gradient-descent",
                title: "Project: Training a model by gradient descent",
                description:
                  "Write the training loop yourself, and check that it finds the same weights as last project's lstsq.",
                type: "project",
                notebook: "training-by-gradient-descent.ipynb",
              },
            ],
          },
          {
            slug: "probability-and-statistics",
            title: "Probability and Statistics",
            description: "Averages, spread, uncertainty and why your model is never 100% sure.",
            lessons: [
              {
                slug: "probability-basics",
                title: "Probability basics",
                description:
                  "What a probability means, how to simulate one, and how to count conditional probabilities from data.",
                type: "lesson",
                notebook: "probability-basics.ipynb",
              },
              {
                slug: "distributions-and-the-normal-curve",
                title: "Distributions and the normal curve",
                description:
                  "Standard deviation, z-scores and the normal curve, and how to check whether data really follows it.",
                type: "lesson",
                notebook: "distributions-and-the-normal-curve.ipynb",
              },
              {
                slug: "samples-and-uncertainty",
                title: "Samples and uncertainty",
                description:
                  "Why every average from a sample is a little wrong, by how much, and what that means for leaderboards.",
                type: "lesson",
                notebook: "samples-and-uncertainty.ipynb",
              },
              {
                slug: "project-is-the-difference-real",
                title: "Project: Is the difference real?",
                description:
                  "Use the bootstrap and a permutation test to decide which differences in the farm survey are real and which are chance.",
                type: "project",
                notebook: "is-the-difference-real.ipynb",
              },
            ],
          },
        ],
      },
    ],
  },
  {
    slug: "machine-learning",
    title: "Machine Learning",
    description:
      "Train classic models, find structure without labels, forecast series in time, build a neural network from scratch, use PyTorch, tackle images and text with deep learning, and learn on networks and graphs.",
    courses: [
      {
        slug: "classic-ml",
        title: "Classic ML with scikit-learn",
        description:
          "Regression, classification, trees and how to tell whether a model is any good.",
        sections: [
          {
            slug: "first-models",
            title: "Your First Models",
            description: "Linear regression and classification, end to end.",
            lessons: [
              {
                slug: "what-is-a-model",
                title: "What is a model?",
                description:
                  "Features, targets, training and test data, and the fit-then-predict pattern every scikit-learn model follows.",
                type: "lesson",
                notebook: "what-is-a-model.ipynb",
              },
              {
                slug: "linear-regression",
                title: "Linear regression",
                description:
                  "Predict a number with scikit-learn, measure the error, and turn text columns into features.",
                type: "lesson",
                notebook: "linear-regression.ipynb",
              },
              {
                slug: "logistic-regression",
                title: "Classification with logistic regression",
                description:
                  "Predict yes or no: turn a score into a probability, and a probability into a decision.",
                type: "lesson",
                notebook: "logistic-regression.ipynb",
              },
              {
                slug: "project-your-first-submission",
                title: "Project: Your first submission",
                description:
                  "A Zindi-style practice competition: train on one file, predict another, and submit in the right format.",
                type: "project",
                notebook: "your-first-submission.ipynb",
              },
            ],
          },
          {
            slug: "evaluating-models",
            title: "Evaluating Models",
            description: "Train/test splits, cross-validation, metrics and overfitting.",
            lessons: [
              {
                slug: "overfitting-and-validation",
                title: "Overfitting and validation",
                description:
                  "Why a model can be perfect on its training data and poor on new data, and how a validation set catches it.",
                type: "lesson",
                notebook: "overfitting-and-validation.ipynb",
              },
              {
                slug: "cross-validation",
                title: "Cross-validation",
                description:
                  "Get a steadier score by testing on every part of the data in turn, and choose settings without fooling yourself.",
                type: "lesson",
                notebook: "cross-validation.ipynb",
              },
              {
                slug: "classification-metrics",
                title: "Classification metrics",
                description:
                  "Confusion matrices, precision, recall, F1, ROC AUC and log loss, and how the threshold trades them off.",
                type: "lesson",
                notebook: "classification-metrics.ipynb",
              },
              {
                slug: "project-public-and-private-leaderboards",
                title: "Project: Public and private leaderboards",
                description:
                  "Choose a threshold by cross-validation or by the public leaderboard, then see which holds up on the private one.",
                type: "project",
                notebook: "public-and-private-leaderboards.ipynb",
              },
            ],
          },
          {
            slug: "trees-and-ensembles",
            title: "Trees and Ensembles",
            description: "Decision trees, random forests and gradient boosting.",
            lessons: [
              {
                slug: "decision-trees",
                title: "Decision trees",
                description:
                  "A model made of yes-or-no questions: how trees split data, read rules, and overfit when they grow too deep.",
                type: "lesson",
                notebook: "decision-trees.ipynb",
              },
              {
                slug: "random-forests",
                title: "Random forests",
                description:
                  "Average hundreds of different trees to cancel out their mistakes, and get a free validation score on the way.",
                type: "lesson",
                notebook: "random-forests.ipynb",
              },
              {
                slug: "gradient-boosting",
                title: "Gradient boosting",
                description:
                  "Add small trees one at a time, each fixing the last ones' errors: the method behind most tabular competition wins.",
                type: "lesson",
                notebook: "gradient-boosting.ipynb",
              },
              {
                slug: "project-maize-trials-competition",
                title: "Project: The maize trials competition",
                description:
                  "Compare linear models, forests and boosting by cross-validation on non-linear data, tune LightGBM, and submit.",
                type: "project",
                notebook: "maize-trials-competition.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "unsupervised-learning",
        title: "Unsupervised Learning",
        description:
          "Find structure without labels: cluster similar rows, compress many features, and flag records that do not fit.",
        sections: [
          {
            slug: "clustering",
            title: "Clustering",
            description: "Group similar rows without being told the groups in advance.",
            lessons: [
              {
                slug: "k-means",
                title: "K-means",
                description:
                  "Put rows into k groups by repeatedly assigning them to the nearest centre and moving the centres to the group mean.",
                type: "lesson",
                notebook: "k-means.ipynb",
              },
              {
                slug: "choosing-k",
                title: "Choosing the number of clusters",
                description:
                  "Use the elbow, the silhouette score and judgement to decide how many clusters the data supports.",
                type: "lesson",
                notebook: "choosing-k.ipynb",
              },
              {
                slug: "hierarchical-and-density",
                title: "Hierarchical and density-based clustering",
                description:
                  "Build a tree of merges, or grow clusters from dense regions and leave noise out.",
                type: "lesson",
                notebook: "hierarchical-and-density.ipynb",
              },
              {
                slug: "project-market-segmentation",
                title: "Project: Market segmentation",
                description:
                  "Find and name farm segments in a made-up survey, then recommend a service for each.",
                type: "project",
                notebook: "clustering.ipynb",
              },
            ],
          },
          {
            slug: "dimensionality-and-anomalies",
            title: "Dimensionality Reduction and Anomalies",
            description:
              "Compress many features into a few, visualise high-dimensional data, and find unusual records.",
            lessons: [
              {
                slug: "pca",
                title: "Principal component analysis",
                description:
                  "Replace correlated features with a few components that keep most of the variation.",
                type: "lesson",
                notebook: "pca.ipynb",
              },
              {
                slug: "tsne-and-umap",
                title: "Visualising with t-SNE and UMAP",
                description:
                  "Make honest two-dimensional pictures of high-dimensional data with t-SNE and UMAP.",
                type: "lesson",
                notebook: "tsne-and-umap.ipynb",
              },
              {
                slug: "anomaly-detection",
                title: "Finding unusual rows",
                description:
                  "Flag rows that do not fit the pattern using robust z-scores, Isolation Forest and Local Outlier Factor.",
                type: "lesson",
                notebook: "anomaly-detection.ipynb",
              },
              {
                slug: "project-flag-suspicious-records",
                title: "Project: Flag suspicious records",
                description:
                  "Build a review list of suspicious delivery records, with reasons, and evaluate what you caught.",
                type: "project",
                notebook: "suspicious-records.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "time-series",
        title: "Time Series Forecasting",
        description:
          "Forecast ordered data honestly: time-based backtests, seasonal baselines, lag and calendar features, and multi-step strategies.",
        sections: [
          {
            slug: "forecasting-basics",
            title: "Forecasting Without Leakage",
            description: "Why order matters, how to split by time, and the baselines every model must beat.",
            lessons: [
              {
                slug: "why-time-series-is-different",
                title: "Why time series is different",
                description:
                  "Trend, season and noise; autocorrelation; and why random splits leak the future into training.",
                type: "lesson",
                notebook: "time-series-intro.ipynb",
              },
              {
                slug: "splitting-time-series",
                title: "Splitting time series",
                description:
                  "Time-based holdouts, expanding-window backtests, TimeSeriesSplit and gaps between train and test.",
                type: "lesson",
                notebook: "time-splits.ipynb",
              },
              {
                slug: "baselines-and-seasonality",
                title: "Baselines and seasonality",
                description:
                  "Naive, seasonal-naive and moving-average forecasts, scored honestly, plus MASE for scale-free judgement.",
                type: "lesson",
                notebook: "baselines.ipynb",
              },
              {
                slug: "project-forecast-prices",
                title: "Project: Forecast market prices",
                description:
                  "Score four baselines on a 90-day holdout, backtest at three origins, and forecast the next month.",
                type: "project",
                notebook: "forecast-prices.ipynb",
              },
            ],
          },
          {
            slug: "features-and-models",
            title: "Features and Models",
            description: "Lag and calendar features, leakage traps, and direct versus recursive multi-step forecasting.",
            lessons: [
              {
                slug: "lag-and-rolling-features",
                title: "Lag and rolling features",
                description:
                  "Yesterday's values as inputs with shift(), shifted rolling means, and the leakage trap that fakes a perfect score.",
                type: "lesson",
                notebook: "lag-features.ipynb",
              },
              {
                slug: "calendar-features",
                title: "Calendar features for seasonality",
                description:
                  "Weekday effects and Fourier terms that are known for every future date, free of charge.",
                type: "lesson",
                notebook: "calendar-features.ipynb",
              },
              {
                slug: "direct-and-recursive",
                title: "Direct and recursive forecasting",
                description:
                  "Feed predictions back step by step, or train one model per horizon — and measure both by horizon.",
                type: "lesson",
                notebook: "direct-recursive.ipynb",
              },
              {
                slug: "project-forecast-sales",
                title: "Project: Forecast stall sales",
                description:
                  "Beat a 52-week seasonal baseline with lag features, backtest on an earlier block, and forecast a quarter.",
                type: "project",
                notebook: "forecast-sales.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "neural-networks-from-scratch",
        title: "Neural Networks from Scratch",
        description:
          "Build a working neural network in plain Python and NumPy, following the book Neural Networks from Scratch.",
        sections: [
          {
            slug: "neurons-and-layers",
            title: "Neurons and Layers",
            description: "A neuron is a weighted sum. A layer is many of them.",
            lessons: [
              {
                slug: "what-is-a-neural-network",
                title: "What is a neural network?",
                description:
                  "Neurons, weights, biases and layers: what a network is made of, coded in plain Python.",
                type: "lesson",
                notebook: "what-is-a-neural-network.ipynb",
              },
              {
                slug: "layers-in-numpy",
                title: "Layers in NumPy",
                description:
                  "Run a layer on a whole batch of samples at once, and stack a second layer on top.",
                type: "lesson",
                notebook: "layers-in-numpy.ipynb",
              },
              {
                slug: "the-dense-layer-class",
                title: "The dense layer class",
                description:
                  "Python classes from scratch, then the book's Layer_Dense, random weights and spiral data.",
                type: "lesson",
                notebook: "the-dense-layer-class.ipynb",
              },
              {
                slug: "project-a-network-without-activations",
                title: "Project: A network without activations",
                description:
                  "Build a two-layer network for spiral data, then prove it's really just one layer, and see what that costs.",
                type: "project",
                notebook: "a-network-without-activations.ipynb",
              },
            ],
          },
          {
            slug: "activations-and-loss",
            title: "Activations and Loss",
            description: "Adding non-linearity, and measuring how wrong the network is.",
            lessons: [
              {
                slug: "activation-functions",
                title: "Activation functions",
                description:
                  "Step, sigmoid and ReLU, why a network needs a bend, and how pairs of ReLU neurons build curves.",
                type: "lesson",
                notebook: "activation-functions.ipynb",
              },
              {
                slug: "softmax",
                title: "Softmax",
                description:
                  "Turn the output layer's numbers into probabilities that add up to 1, without overflowing.",
                type: "lesson",
                notebook: "softmax.ipynb",
              },
              {
                slug: "loss-and-accuracy",
                title: "Loss and accuracy",
                description:
                  "Categorical cross-entropy, clipping, class inheritance, and how wrong a random network is.",
                type: "lesson",
                notebook: "loss-and-accuracy.ipynb",
              },
              {
                slug: "project-searching-for-weights",
                title: "Project: Searching for weights",
                description:
                  "Train a network by trying random weights, then random changes, and find out how far guessing gets you.",
                type: "project",
                notebook: "searching-for-weights.ipynb",
              },
            ],
          },
          {
            slug: "backpropagation-and-optimisers",
            title: "Backpropagation and Optimisers",
            description: "How the network learns from its mistakes.",
            lessons: [
              {
                slug: "backpropagation-by-hand",
                title: "Backpropagation by hand",
                description:
                  "The chain rule through one neuron, and why a softmax output's error is simply prediction minus target.",
                type: "lesson",
              },
              {
                slug: "backpropagation-in-code",
                title: "Backpropagation in code",
                description:
                  "Add a backward pass to the dense layer, ReLU, softmax and loss, then connect them in the right order.",
                type: "lesson",
                notebook: "backpropagation-in-code.ipynb",
              },
              {
                slug: "optimisers-and-learning-rates",
                title: "Optimisers and learning rates",
                description:
                  "Gradient descent, batches, learning rates and momentum: how far to step, and how often.",
                type: "lesson",
              },
              {
                slug: "project-train-the-spiral",
                title: "Project: Train the spiral network",
                description:
                  "Finish the backward pass and train the network you built by hand, then compare it with random search.",
                type: "project",
                notebook: "train-the-spiral.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "pytorch-basics",
        title: "PyTorch Basics",
        description: "Do what you built by hand, in a fraction of the code.",
        sections: [
          {
            slug: "tensors-and-autograd",
            title: "Tensors and Autograd",
            description: "PyTorch's arrays, and gradients for free.",
            lessons: [
              {
                slug: "tensors",
                title: "Tensors",
                description:
                  "PyTorch's arrays: shapes, dtypes, devices, and the operations you already know from NumPy.",
                type: "lesson",
                notebook: "pytorch-tensors.ipynb",
              },
              {
                slug: "autograd",
                title: "Autograd",
                description:
                  "Ask PyTorch for a gradient, and let it work out the chain rule for you.",
                type: "lesson",
                notebook: "pytorch-autograd.ipynb",
              },
              {
                slug: "building-a-model",
                title: "Building a model",
                description:
                  "Put layers in an nn.Module, choose a loss and an optimiser, and take one training step.",
                type: "lesson",
              },
              {
                slug: "project-your-first-pytorch-network",
                title: "Project: Your first PyTorch network",
                description:
                  "Rebuild the spiral network in PyTorch and train it with the optimiser doing the hard work.",
                type: "project",
                notebook: "first-pytorch-network.ipynb",
              },
            ],
          },
          {
            slug: "training-loops",
            title: "Training Loops",
            description: "Datasets, batches, epochs and a model that trains on a GPU.",
            lessons: [
              {
                slug: "datasets-and-dataloaders",
                title: "Datasets and DataLoaders",
                description:
                  "Feed a model one batch at a time, with shuffling and a separate validation set.",
                type: "lesson",
              },
              {
                slug: "the-training-loop",
                title: "The training loop",
                description:
                  "Epochs, batches, zeroed gradients and a validation pass: the loop every PyTorch project uses.",
                type: "lesson",
                notebook: "pytorch-training-loop.ipynb",
              },
              {
                slug: "saving-and-loading-models",
                title: "Saving and loading models",
                description:
                  "Keep the weights, not the whole notebook, and reload them to make predictions later.",
                type: "lesson",
              },
              {
                slug: "project-train-a-classifier",
                title: "Project: Train a classifier",
                description:
                  "Train a PyTorch classifier on a tabular dataset, track validation loss, and keep the best epoch.",
                type: "project",
                notebook: "pytorch-classifier.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "deep-learning",
        title: "Deep Learning",
        description:
          "Go beyond tabular data: convolutional networks for images, and embeddings, sequence models and attention for text.",
        sections: [
          {
            slug: "images-and-convolutions",
            title: "Images and Convolutional Networks",
            description: "Teach a network to see local patterns, then borrow a pretrained one.",
            lessons: [
              {
                slug: "convolutions-and-feature-maps",
                title: "Convolutions and feature maps",
                description:
                  "Slide small filters across an image, shrink the picture with pooling, and count the parameters.",
                type: "lesson",
                notebook: "convolutions.ipynb",
              },
              {
                slug: "building-a-cnn",
                title: "Building a convolutional network",
                description:
                  "Stack conv-pool blocks into a working image classifier and test it with flipped images.",
                type: "lesson",
                notebook: "building-a-cnn.ipynb",
              },
              {
                slug: "transfer-learning",
                title: "Transfer learning",
                description:
                  "Reuse a backbone pretrained on millions of photos and train only a small head on your data.",
                type: "lesson",
                notebook: "transfer-learning.ipynb",
              },
              {
                slug: "project-crop-disease-images",
                title: "Project: Classify crop disease images",
                description:
                  "Train a CNN on synthetic leaf images, beat a colour baseline honestly, and report its limits.",
                type: "project",
                notebook: "classify-leaves.ipynb",
              },
            ],
          },
          {
            slug: "text-and-sequences",
            title: "Text and Sequences",
            description: "Turn words and ordered steps into vectors, then attend to what matters.",
            lessons: [
              {
                slug: "embeddings-and-word-vectors",
                title: "Embeddings and word vectors",
                description:
                  "Replace one-hot words with learned vectors and average a message into one classifiable vector.",
                type: "lesson",
                notebook: "embeddings.ipynb",
              },
              {
                slug: "sequence-models",
                title: "Sequence models",
                description:
                  "Read steps in order with an LSTM, and know when a simple summary does the same job.",
                type: "lesson",
                notebook: "sequence-models.ipynb",
              },
              {
                slug: "attention-and-transformers",
                title: "Attention and transformers",
                description:
                  "Let the model emphasise the words that matter, from attention pooling to self-attention.",
                type: "lesson",
                notebook: "attention.ipynb",
              },
              {
                slug: "project-classify-messages",
                title: "Project: Classify market messages",
                description:
                  "Sort made-up office messages with TF-IDF and EmbeddingBag baselines, and inspect every error.",
                type: "project",
                notebook: "classify-messages.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "networks-and-graphs",
        title: "Networks and Graphs",
        description:
          "Learn from links: communities and centrality in trader and supply networks, link prediction, graph neural networks, and fraud-ring detection.",
        sections: [
          {
            slug: "graphs-and-communities",
            title: "Graphs and Communities",
            description: "Represent networks honestly, find their important nodes, and recover hidden groups.",
            lessons: [
              {
                slug: "representing-graphs",
                title: "Representing graphs",
                description:
                  "Nodes, edges, adjacency matrices and edge tables — plus directed, weighted edges and components.",
                type: "lesson",
                notebook: "representing-graphs.ipynb",
              },
              {
                slug: "centrality-and-influence",
                title: "Centrality and influence",
                description:
                  "Degree, betweenness, closeness and eigenvector centrality: four different questions about importance.",
                type: "lesson",
                notebook: "centrality.ipynb",
              },
              {
                slug: "community-detection",
                title: "Community detection",
                description:
                  "Modularity, greedy communities, and scoring a grouping with NMI and ARI when labels are arbitrary.",
                type: "lesson",
                notebook: "communities.ipynb",
              },
              {
                slug: "project-find-trader-groups",
                title: "Project: Find trader groups",
                description:
                  "Recover hidden trading circles with two methods, test stability, and describe each group.",
                type: "project",
                notebook: "find-trader-groups.ipynb",
              },
            ],
          },
          {
            slug: "learning-on-graphs",
            title: "Learning on Graphs",
            description: "Classify nodes, predict missing links, propagate features, and flag a fraud ring.",
            lessons: [
              {
                slug: "node-features-and-classification",
                title: "Node features and classification",
                description:
                  "Turn degree, clustering and centrality into features that predict a node's role — and know when that leaks.",
                type: "lesson",
                notebook: "node-classification.ipynb",
              },
              {
                slug: "link-prediction",
                title: "Link prediction",
                description:
                  "Hide edges and rank the missing ones with common neighbours, Jaccard, Adamic–Adar and preferential attachment.",
                type: "lesson",
                notebook: "link-prediction.ipynb",
              },
              {
                slug: "message-passing-and-gnns",
                title: "Message passing and graph neural networks",
                description:
                  "Average neighbours into features, build a two-layer GCN, and learn when propagation hurts.",
                type: "lesson",
                notebook: "gnns.ipynb",
              },
              {
                slug: "project-flag-suspicious-accounts",
                title: "Project: Flag suspicious accounts",
                description:
                  "Find a planted fraud ring in a transaction network with community density and anomaly ranking.",
                type: "project",
                notebook: "flag-accounts.ipynb",
              },
            ],
          },
        ],
      },
    ],
  },
  {
    slug: "competing-on-zindi",
    title: "Competing on Zindi",
    description:
      "Turn what you know into leaderboard scores on real African data problems.",
    courses: [
      {
        slug: "how-competitions-work",
        title: "How Competitions Work",
        description:
          "Reading a challenge, validating honestly and engineering features that matter.",
        sections: [
          {
            slug: "anatomy-of-a-competition",
            title: "Anatomy of a Competition",
            description: "Data, metric, submission file, public and private leaderboards.",
            lessons: [
              {
                slug: "how-a-competition-works",
                title: "How a competition works",
                description:
                  "The host, the data, the metric, the leaderboard and the rules: what you are actually entering.",
                type: "lesson",
              },
              {
                slug: "reading-the-data-and-rules",
                title: "Reading the data and rules",
                description:
                  "Train, test and sample submission files, the data dictionary, and the limits that shape your approach.",
                type: "lesson",
              },
              {
                slug: "making-a-submission",
                title: "Making a submission",
                description:
                  "A reproducible pipeline, a baseline you can trust, and a submission that passes the format checks.",
                type: "lesson",
              },
              {
                slug: "project-a-practice-competition",
                title: "Project: A practice competition",
                description:
                  "Write a competition brief, build a baseline and a validated model, and submit it correctly.",
                type: "project",
                notebook: "practice-competition.ipynb",
              },
            ],
          },
          {
            slug: "validation-and-leaderboards",
            title: "Validation and Leaderboards",
            description: "Why the public leaderboard lies, and how to trust your own scores.",
            lessons: [
              {
                slug: "public-and-private-leaderboards",
                title: "Public and private leaderboards",
                description:
                  "Two slices of the test set, a shake-up, and the temptation to tune to the number you can see.",
                type: "lesson",
              },
              {
                slug: "choosing-a-validation-scheme",
                title: "Choosing a validation scheme",
                description:
                  "Holdout, k-fold, grouped and time-based splits: choose one that looks like the private test set.",
                type: "lesson",
                notebook: "choosing-validation.ipynb",
              },
              {
                slug: "leakage-and-shortcuts",
                title: "Leakage and shortcuts",
                description:
                  "Duplicate rows, future information and target leaks that make a model look brilliant and score badly.",
                type: "lesson",
              },
              {
                slug: "project-build-a-trustworthy-leaderboard",
                title: "Project: Build a trustworthy leaderboard",
                description:
                  "Design a validation scheme, simulate a public and private split, and report what you would trust.",
                type: "project",
                notebook: "trustworthy-leaderboard.ipynb",
              },
            ],
          },
          {
            slug: "feature-engineering",
            title: "Feature Engineering",
            description: "Turning raw columns into signals a model can use.",
            lessons: [
              {
                slug: "features-from-dates-and-text",
                title: "Features from dates and text",
                description:
                  "Turn timestamps into seasons, weekdays and gaps, and turn free text into counts and vectors.",
                type: "lesson",
              },
              {
                slug: "encoding-categorical-data",
                title: "Encoding categorical data",
                description:
                  "One-hot, ordinal, frequency and target encoding, and what to do with categories the test set has never seen.",
                type: "lesson",
                notebook: "encoding-categories.ipynb",
              },
              {
                slug: "choosing-features",
                title: "Choosing features",
                description:
                  "More columns are not always better: correlations, importances and the cost of noise.",
                type: "lesson",
              },
              {
                slug: "project-engineer-features",
                title: "Project: Engineer features",
                description:
                  "Build and test new features on the maize trials data, and keep only the ones that earn their place.",
                type: "project",
                notebook: "feature-engineering.ipynb",
              },
            ],
          },
        ],
      },
      {
        slug: "capstone",
        title: "Capstone",
        description: "Enter a real Zindi challenge from start to final submission.",
        sections: [
          {
            slug: "capstone-challenge",
            title: "Capstone Challenge",
            description: "Pick a live or past challenge and take it from data to submission.",
            lessons: [
              {
                slug: "the-capstone-brief",
                title: "The capstone brief",
                description:
                  "Choose a challenge you can finish, read its rules and metric, and decide what success means.",
                type: "lesson",
              },
              {
                slug: "planning-the-work",
                title: "Planning the work",
                description:
                  "A realistic two-week plan: baseline, validation, experiments, submission and write-up.",
                type: "lesson",
              },
              {
                slug: "writing-up-a-solution",
                title: "Writing up a solution",
                description:
                  "Explain the problem, your validation, what worked and what didn't, so someone else can reproduce it.",
                type: "lesson",
              },
              {
                slug: "project-capstone-submission",
                title: "Project: Capstone submission",
                description:
                  "Take one challenge from raw data to a final submission, with a written solution and a score to defend.",
                type: "project",
                notebook: "capstone-submission.ipynb",
              },
            ],
          },
        ],
      },
    ],
  },
];
