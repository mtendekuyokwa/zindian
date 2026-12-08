# References

Sources used to plan and write the course, grouped by where they are used.
Every link was checked on 2026-12-08.

## Course structure

The site copies The Odin Project's model: curated external resources, short
original framing, and a project after every 3–4 lessons. Its curriculum is open
source at <https://github.com/TheOdinProject/curriculum> (licensed CC BY-NC-SA 4.0,
so we follow its structure but write our own text).

- The Odin Project: https://www.theodinproject.com/
- How this course will work: https://www.theodinproject.com/lessons/foundations-how-this-course-will-work
  (assigned in our lesson "How this course works")
- Motivation and mindset: https://www.theodinproject.com/lessons/foundations-motivation-and-mindset
  (assigned in "Motivation and mindset")
- Asking for help: https://www.theodinproject.com/lessons/foundations-asking-for-help
  (assigned in "Asking for help")

How Odin works, in short:

- **Hierarchy**: Path → Course → Section → Lesson/Project.
- **Lesson layout**: Introduction → Lesson overview → custom sections →
  Assignment → Knowledge check → Additional resources. Lesson bodies are
  Markdown files in a Git repo; titles and order live separately.
- **Projects** come after a few lessons, give requirements but no solution, and
  learners share their work with the community.
- **Philosophy**: aggregate the best free material instead of rewriting it;
  learn by building; get stuck, research, then ask well-formed questions.

## Other ML courses (for comparison and "additional resources")

- r/learnmachinelearning course recommendations: https://www.reddit.com/r/learnmachinelearning/comments/1ueee3d/best_ml_courses_recommendation/
- Google Machine Learning Crash Course: https://developers.google.com/machine-learning/crash-course
- fast.ai Practical Deep Learning: https://course.fast.ai/
- Kaggle Learn, Python: https://www.kaggle.com/learn/python (assigned across the Python section)
- Kaggle Learn, Intro to Machine Learning: https://www.kaggle.com/learn/intro-to-machine-learning (for the Machine Learning path)
- Neural Networks from Scratch (book + site): https://nnfs.io/ (the basis of the
  "Neural Networks from Scratch" course; a copy of the book is in this folder for
  the authors' reference only. Don't commit or redistribute it.)
- Elements of AI: https://www.elementsofai.com/ (assigned in "Why AI matters here")

## Free books and tutorials assigned in the lessons

Checked against what Colab actually runs (see CONTRIBUTING.md): in November
2026, Python 3.13, NumPy 2.4.6, pandas 2.2.3, matplotlib 3.10.0, seaborn 0.13.2.

- *Python Data Science Handbook*, Jake VanderPlas (free online):
  https://jakevdp.github.io/PythonDataScienceHandbook/
  Chapters 2 (NumPy) and 3 (pandas) are assigned throughout Working with Data.
  Chapter 4 (matplotlib) is **out of date**: `plt.style.use('seaborn-whitegrid')`
  and `normed=True` now fail, and its seaborn page uses removed functions
  (`sns.factorplot`). Only 04.01 and 04.02 are assigned, with a note giving the fix.
- *Fundamentals of Data Visualization*, Claus Wilke (free online, no code):
  https://clauswilke.com/dataviz/ (assigned in Visualising Data)
- pandas getting started tutorials: https://pandas.pydata.org/docs/getting_started/intro_tutorials/index.html
  (the site documents pandas 3, which prints text columns as `str`; lessons say so)
- NumPy beginners' guide: https://numpy.org/doc/stable/user/absolute_beginners.html
- matplotlib quick start: https://matplotlib.org/stable/users/explain/quick_start.html
- seaborn tutorials: https://seaborn.pydata.org/tutorial.html
- Kaggle Learn, Pandas: https://www.kaggle.com/learn/pandas and Data Visualization:
  https://www.kaggle.com/learn/data-visualization (Kaggle blocks automated link checks)
- W3Schools NumPy and pandas pages, for short hands-on practice.
- From Data to Viz (chart chooser): https://www.data-to-viz.com/
- *Neural Networks from Scratch*: the book's free animations (nnfs.io/<code>, one per
  figure, e.g. https://nnfs.io/jei/ for the matrix product) and sentdex's free video
  series that follows the book (P.3 The Dot Product, P.4 Batches, Layers, and Objects)
  are assigned in Maths Intuition for ML. The lessons on vectors and matrices follow
  the order of the book's chapter 2; derivatives and gradients follow chapters 7–8.
  The Neural Networks from Scratch course follows the book chapter by chapter, with its
  example numbers. Neurons and Layers covers chapters 1–3 and assigns P.1 Intro and
  Neuron Code, P.2 Coding a Layer and the rest of P.4, plus the animations at nnfs.io/bru,
  mxo, qtb, ntr, lqw, vyu and gjw. The book is paid; lessons never assume learners have it.
  The book's chapter code: https://github.com/Sentdex/nnfs_book. Its `nnfs` package is not
  used: the notebooks define their own `spiral_data` (CS231n's formula, Python's `random`).
  Activations and Loss covers chapters 4–5, with a project on chapter 6 (random search),
  and assigns P.5 Hidden Layer Activation Functions, P.6 Softmax Activation, P.7
  Calculating Loss with Categorical Cross-Entropy and P.8 Implementing Loss, plus the
  animations at nnfs.io/mvp and moo. P.9 Introducing Optimization and derivatives is an
  additional resource on the project.
- Python tutorial, "Inheritance":
  https://docs.python.org/3.13/tutorial/classes.html#inheritance (assigned in Loss and
  accuracy, for the book's `Loss` base class)
- Google Machine Learning Crash Course, neural networks: activation functions and
  multi-class (softmax) pages, https://developers.google.com/machine-learning/crash-course/neural-networks
- 3Blue1Brown, "But what is a neural network?" (Deep learning chapter 1):
  https://www.youtube.com/watch?v=aircAruvnKk (assigned in What is a neural network?)
- Python tutorial, "A First Look at Classes":
  https://docs.python.org/3.13/tutorial/classes.html#a-first-look-at-classes
  (assigned in The dense layer class; the course hadn't covered classes before)
- Stanford CS231n notes: https://cs231n.github.io/neural-networks-1/ and the spiral
  data case study https://cs231n.github.io/neural-networks-case-study/
- 3Blue1Brown, Essence of linear algebra, as text lessons and videos:
  https://www.3blue1brown.com/topics/linear-algebra
- *Mathematics for Machine Learning*, Deisenroth, Faisal and Ong (free PDF):
  https://mml-book.github.io/ (additional resource only: formal)
- Google Machine Learning Crash Course, linear regression:
  https://developers.google.com/machine-learning/crash-course/linear-regression
  (and its Loss, Gradient descent and Hyperparameters pages, assigned in Gradient descent)
- 3Blue1Brown, Essence of calculus and the neural network lessons (text versions):
  https://www.3blue1brown.com/topics/calculus,
  https://www.3blue1brown.com/lessons/gradient-descent,
  https://www.3blue1brown.com/lessons/backpropagation-calculus
- *Think Stats*, 3rd edition, Allen Downey (free online, Python, every chapter runs in Colab):
  https://allendowney.github.io/ThinkStats/ (chapters 5, 8 and 9 assigned in Probability and Statistics)
- *Seeing Theory*, Brown University's interactive visual introduction to probability and
  statistics: https://seeing-theory.brown.edu/
- *OpenIntro Statistics* (free textbook): https://www.openintro.org/book/os/
- StatQuest with Josh Starmer (YouTube): the normal distribution, mean/variance/sd,
  bootstrapping and p-values videos
- scikit-learn 1.6 documentation (the version Colab ships): https://scikit-learn.org/1.6/
  (Getting started; linear models user guide)
- Kaggle Learn, Intro to Machine Learning (assigned in Your First Models; uses decision
  trees on house prices)
- Google Machine Learning Crash Course: categorical data and one-hot encoding,
  logistic regression, the sigmoid, and thresholds
- *Python Data Science Handbook* chapter 5: 05.01 and the "Simple Linear Regression"
  part of 05.06 are assigned. 05.02 uses `sklearn.cross_validation` and `GMM`, both
  removed from scikit-learn, so it is not assigned.
- StatQuest: linear regression, logistic regression, bias and variance, cross-validation,
  the confusion matrix, ROC and AUC, and sensitivity and specificity videos
- scikit-learn 1.6 user guide: cross-validation, metrics and scoring, common pitfalls
  (data leakage), nearest neighbours (assigned in Evaluating Models)
- Google Machine Learning Crash Course: dividing datasets, overfitting, thresholds and the
  confusion matrix, accuracy/precision/recall, ROC and AUC
- Google's free Decision Forests course: https://developers.google.com/machine-learning/decision-forests
  (Decision trees, Growing decision trees, Random Forest, Gradient Boosted Decision Trees pages)
- LightGBM 4.6.0 docs (Colab's version): https://lightgbm.readthedocs.io/en/v4.6.0/
- XGBoost docs: https://xgboost.readthedocs.io/en/stable/ (XGBoost 3.4.1 is on Colab; not used in
  exercises because installing it locally pulls a large CUDA package)
- StatQuest: decision and regression trees, random forests, gradient boost and XGBoost videos
- *Python Data Science Handbook* 05.08 (random forests) is **not** assigned: it imports
  `sklearn.cross_validation` and a local helpers module.
- *Python Data Science Handbook* 05.03 (model validation) is **not** assigned: it imports
  `sklearn.cross_validation`, `sklearn.grid_search` and `sklearn.learning_curve`, all removed.
- Additional resources for optimisation: Sebastian Ruder's overview of gradient descent
  algorithms (https://www.ruder.io/optimizing-gradient-descent/), Distill's "Why Momentum
  Really Works" (https://distill.pub/2017/momentum/), Karpathy's micrograd
  (https://github.com/karpathy/micrograd)
- World Bank LSMS (real household and farm surveys, including Malawi): https://www.worldbank.org/en/programs/lsms

## Unsupervised learning

- scikit-learn 1.6 user guide: [Clustering](https://scikit-learn.org/1.6/modules/clustering.html)
  (k-means, hierarchical clustering, DBSCAN, HDBSCAN and performance evaluation),
  [decomposition](https://scikit-learn.org/1.6/modules/decomposition.html)
  (PCA), [manifold learning](https://scikit-learn.org/1.6/modules/manifold.html)
  (t-SNE) and [outlier detection](https://scikit-learn.org/1.6/modules/outlier_detection.html)
  (Isolation Forest, Local Outlier Factor).
- scikit-learn examples assigned in the lessons:
  [selecting the number of clusters with silhouette analysis](https://scikit-learn.org/1.6/auto_examples/cluster/plot_kmeans_silhouette_analysis.html),
  the [DBSCAN demo](https://scikit-learn.org/1.6/auto_examples/cluster/plot_dbscan.html),
  [comparing clustering algorithms](https://scikit-learn.org/1.6/auto_examples/cluster/plot_cluster_comparison.html),
  [PCA on the iris data](https://scikit-learn.org/1.6/auto_examples/decomposition/plot_pca_iris.html),
  [Isolation Forest](https://scikit-learn.org/1.6/auto_examples/ensemble/plot_isolation_forest.html)
  and the [anomaly comparison](https://scikit-learn.org/1.6/auto_examples/miscellaneous/plot_anomaly_comparison.html).
- StatQuest with Josh Starmer (YouTube): the
  [k-means](https://www.youtube.com/watch?v=4b5d3muPQmA),
  [hierarchical clustering](https://www.youtube.com/watch?v=7xHsRkOdVwo),
  [DBSCAN](https://www.youtube.com/watch?v=RDZUdRSDOok),
  [PCA](https://www.youtube.com/watch?v=FgakZw6K1QQ) and
  [t-SNE](https://www.youtube.com/watch?v=NEaUSP4YerM) videos.
- Distill, [How to Use t-SNE Effectively](https://distill.pub/2016/misread-tsne/),
  assigned in Visualising with t-SNE and UMAP.
- [UMAP documentation](https://umap-learn.readthedocs.io/en/latest/), for the
  optional UMAP section; `umap-learn` is not installed in Colab by default, so
  the notebook shows `pip install umap-learn` but does not require it.
- *Python Data Science Handbook* chapters
  [05.09 (PCA)](https://jakevdp.github.io/PythonDataScienceHandbook/05.09-principal-component-analysis.html)
  and [05.11 (k-means)](https://jakevdp.github.io/PythonDataScienceHandbook/05.11-k-means.html)
  are additional resources. The chapters on model validation and manifold
  learning are not assigned because they use removed scikit-learn APIs.
- The unsupervised notebooks use ranges in their check cells rather than exact
  numbers: k-means starts from random centres and t-SNE is stochastic, so small
  version differences change the labels and scores slightly. The project
  checklist quotes values from scikit-learn 1.6.1.

## Networks and graphs

- NetworkX documentation assigned in the lessons:
  [tutorial](https://networkx.org/documentation/stable/tutorial.html),
  [centrality](https://networkx.org/documentation/stable/reference/algorithms/centrality.html),
  [community](https://networkx.org/documentation/stable/reference/algorithms/community.html),
  [link prediction](https://networkx.org/documentation/stable/reference/algorithms/link_prediction.html)
  and the [generator reference](https://networkx.org/documentation/stable/reference/generators.html).
- [PyTorch Geometric documentation](https://pytorch-geometric.readthedocs.io/en/latest/)
  is linked for the GNN lesson's scale-up path; the notebook hand-rolls a
  two-layer GCN in plain PyTorch so no extra dependency is needed.
- The course notebooks use made-up networks generated in
  `scripts/nb_networks.py` with fixed `random.Random` seeds: a 90-node
  planted-partition graph (331 edges), a 60-node supply chain, and a
  300-account transaction graph (637 edges) with a planted 15-account ring.
  Notebook results were validated with NetworkX 3.7 and PyTorch 2.15 (CPU);
  `label_propagation_communities` has no `seed` argument in NetworkX 3.7, so
  the lessons do not pass one. Check cells assert ranges.

## Time series forecasting

- *Forecasting: Principles and Practice* (Hyndman and Athanasopoulos, free
  online edition at otexts.com), chapters assigned in the lessons:
  [introduction](https://otexts.com/fpp3/intro.html),
  [simple methods](https://otexts.com/fpp3/simple-methods.html) and
  [regression](https://otexts.com/fpp3/regression.html). Two guessed chapter
  URLs (`tsibble.html`, `time-splitting.html`) return 404, so only the
  verified chapter URLs above are linked.
- scikit-learn's
  [TimeSeriesSplit documentation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html).
- statsmodels' [time series analysis](https://www.statsmodels.org/stable/tsa.html)
  documentation, linked as the route to decomposition and ARIMA-style models.
- The course notebooks use made-up series generated in
  `scripts/nb_time_series.py`: 1,095 days of maize prices with built-in
  trend, weekly and annual patterns, and 260 weeks of stall sales. The
  notebook check cells assert RMSE ranges rather than exact values; results
  were validated with scikit-learn (lag Ridge 12.3 and lag+calendar Ridge
  10.8 on the prices holdout, against seasonal-naive 13.6).

## Deep learning

- PyTorch tutorials assigned in the lessons: the
  [CIFAR-10 tutorial](https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html)
  (convolutional networks), the
  [transfer learning / fine-tuning tutorial](https://pytorch.org/tutorials/beginner/finetuning_torchvision_models_tutorial.html),
  the [transformer tutorial](https://pytorch.org/tutorials/beginner/transformer_tutorial.html)
  and the [NLP from scratch series](https://pytorch.org/tutorials/intermediate/nlp_from_scratch_index.html).
- PyTorch and torchvision references:
  [Conv2d](https://pytorch.org/docs/stable/generated/torch.nn.Conv2d.html),
  [LSTM](https://pytorch.org/docs/stable/generated/torch.nn.LSTM.html),
  the [torchvision model zoo](https://pytorch.org/vision/stable/models.html)
  and [transforms](https://pytorch.org/vision/stable/transforms.html).
  The older blitz CNN and word-embedding tutorial URLs now return 404, so the
  lessons link the current tutorials instead.
- *Dive into Deep Learning* (d2l.ai) chapters assigned as additional reading:
  [convolutions](https://d2l.ai/chapter_convolutional-neural-networks/conv-layer.html),
  [LeNet](https://d2l.ai/chapter_convolutional-neural-networks/lenet.html),
  [recurrent neural networks](https://d2l.ai/chapter_recurrent-neural-networks/rnn.html)
  and word embeddings.
- Jay Alammar, [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/),
  assigned in Attention and transformers.
- The Hugging Face [NLP course](https://huggingface.co/learn/nlp-course) is
  linked as the route to pretrained transformer models; note that its
  examples need an account for some exercises, so it is an additional
  resource, not an assignment requirement.
- scikit-learn's [TF-IDF documentation](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-vectorizer-examples)
  for the messages project baseline.
- The transfer-learning notebook uses a randomly initialised ResNet-18
  (`weights=None`) so nothing is downloaded; loading pretrained weights is an
  optional exercise. Notebook check cells assert ranges, not exact accuracies,
  because training is stochastic and results vary slightly by version.

## PyTorch and backpropagation

- PyTorch basics tutorials, in six short sections (tensors, autograd, datasets,
  transforms, models, optimisation, save/load):
  https://pytorch.org/tutorials/beginner/basics/intro.html
  Assigned across the PyTorch Basics course.
- PyTorch documentation, for modules, serialization and autograd mechanics:
  https://pytorch.org/docs/stable/index.html
- PyTorch examples repository: https://github.com/pytorch/examples
- The *Neural Networks from Scratch* videos P.9–P.11 cover optimisation and
  backpropagation and are assigned in Backpropagation and Optimisers. The spiral
  network in the book's chapter 9 has two hidden layers of 64 neurons; the course
  project's checklist uses one hidden layer so the target numbers can be checked
  independently in NumPy.

## Zindi

- Zindi (zindi.africa now redirects here): https://zindi.world
- Competitions: https://zindi.world/competitions (used in every Competing on
  Zindi lesson as the place to find a live or past challenge)
- Beginner courses: https://zindi.world/courses?difficulties%5B%5D=beginner
- Candidate capstone challenge: https://zindi.world/competitions/climate-risk-health-prediction-challenge
- Kaggle's [Intermediate Machine Learning](https://www.kaggle.com/learn/intermediate-machine-learning)
  course is the additional resource for leakage. Kaggle blocks automated link
  checks, so the URL was checked by hand.

## Talks by Prof. Vukosi Marivate

He leads Data Science for Social Impact at the University of Pretoria. Titles
and channels confirmed via YouTube.

| Talk | Length | Where it's used |
| --- | --- | --- |
| [AI as Our Mirror (TEDxPretoria)](https://www.youtube.com/watch?v=TPr6_8frh08) | 11 min | "Why AI matters here": main assignment |
| [Building AI in Africa and shaping global governance (BusinessTech)](https://www.youtube.com/watch?v=YuPbJJFSAp4) | 34 min | "Why AI matters here": choose one |
| [Language AI as Critical Infrastructure for Africa's Digital Sovereignty (The Rundown)](https://www.youtube.com/watch?v=3rCllBmF5E8) | 29 min | "Why AI matters here": choose one |
| [AfricanML: Where to next? (IndabaX South Africa 2022)](https://www.youtube.com/watch?v=Xnj_9Q5GoR8) | 57 min | Additional resources; good for the competitions path |
| [CTRL+J Africa keynote](https://www.youtube.com/watch?v=k4AJ02qmTKI) | 11 min | Additional resources; good for a future NLP lesson |
| [Governing AI in Africa (Deep Learning Indaba 2026)](https://www.youtube.com/watch?v=c9yquq1absw) | unknown | Additional resources; good for a future ethics lesson |
| [Deep Learning Africa, 64th Conversation (ComputingUp)](https://www.youtube.com/watch?v=rTc1LoynpaU) | 56 min | Not used yet (careers) |
| [Riendzo ri lehile: NLP for African languages (UP lecture)](https://www.youtube.com/watch?v=N2GCuzFu43c) | 65 min | Not used yet (advanced NLP) |
| [Beyond the Symbols: inaugural lecture](https://www.youtube.com/watch?v=tpdS2UQNkD4) | 58 min | Not used yet (advanced NLP) |

Also: DSFSI https://www.dsfsi.co.za/ and its channel https://www.youtube.com/@dsfsi_research

Note: https://www.youtube.com/watch?v=PyKBjhOIIt0 is **not** a Vukosi talk. It is
"Africa@COP28: Interview with Kate Kallot, CEO Amini AI" (African Development
Bank, 2 min). It's used as a short "AI startups in Africa" clip.

## African and Malawian AI (from the chapter's notes)

- Chichewa speech-to-text research: https://dmatekenya.github.io/Chichewa-Speech2Text/
- Chichewa transcriber demo: https://huggingface.co/spaces/dmatekenya/chichewa-transcriber
- Llama 3.1 8B Chichewa text-to-SQL: https://huggingface.co/johneze/Llama-3.1-8B-Instruct-chichewa-text2sql
- MasakhaNER: https://huggingface.co/datasets/masakhane/masakhaner
- Chichewa dataset on Zenodo: https://zenodo.org/records/6595625
- Google WaxalNLP dataset: https://huggingface.co/datasets/google/WaxalNLP
- Mansa (African Languages Lab): https://www.africanlanguageslab.com/products/mansa (also the site's design reference)
- Masakhane: https://www.masakhane.io/
- Deep Learning Indaba: https://deeplearningindaba.com/
- Black in AI community: https://www.blackinai.org/community
- mwBTFreddy (Kuyesera AI Lab, MUBAS): pre/post Cyclone Freddy satellite images
  of buildings in Blantyre; won Zindi's AI for Equity challenge. Add a link
  once the public dataset page is confirmed.

## Data

- WFP food prices for Malawi (real prices, for after the Python project):
  https://data.humdata.org/dataset/wfp-food-prices-for-malawi
- Everything in `public/data/` is **synthetic** practice data generated by
  `scripts/build_notebooks.py` and its `nb_<section>.py` modules: market prices,
  rainfall, the farm survey (raw and clean) and the district rainfall table.
  None of it is real. The grey leaf spot field survey (Train/Test/SampleSubmission
  in the First Models project) is also made up; the disease is real. So are the maize
  variety trials (Trees and Ensembles), generated with plausible non-linear effects.
- The spiral data in Neurons and Layers is made up too, generated inside the notebooks
  (and for the diagram by `scripts/nb_neurons.py`, which produces identical points).
  The "vertical" data in the Searching for Weights project is made up the same way.
- The Unsupervised Learning course uses two more made-up tables, both generated by
  `scripts/nb_unsupervised.py`: a survey of 360 farms with four hidden farm types
  (`farm-segments.csv`), and 400 produce deliveries with 20 planted anomalies for the
  lesson (`deliveries.csv`). The project uses a separate 600-delivery table with 30
  planted anomalies. The patterns are plausible; the farms, deliveries and anomalies
  are invented.
- The Deep Learning course generates its practice data inside the notebooks
  (`scripts/nb_deep_learning.py`): synthetic 32 by 32 leaf images in three classes
  (healthy, leaf spot, yellowing) built from colour-and-spot rules, 600 templated
  market messages in four classes, and 450 made-up price-trend series. All are
  deliberately easy; the lessons and project checklists say so. Notebook results
  were validated with PyTorch 2.15 (CPU), and check cells use ranges because
  training is stochastic.
- The Competing on Zindi notebooks reuse those synthetic tables: the validation and
  leakage notebooks use the grey leaf spot survey, the encoding and feature-engineering
  notebooks use the maize trials. The practice competition and capstone notebooks are
  templates. The practice competition is filled with the grey leaf spot files so that it
  runs end to end; the capstone asks the learner to supply a real challenge's files.

## Design

Colours, type and radii follow https://www.africanlanguageslab.com/products/mansa:
warm paper `#fcf9f3`, brown ink `#211d16`, yellow accent `#ffc94a`, Clash Grotesk
headings, General Sans body text, Fragment Mono labels. All tokens are in
`app/app.css`.
