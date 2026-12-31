<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./profile/hero/hero-still.png">
  <img src="./profile/hero/hero.gif" alt="Abira Wisnunggal, AI Engineer. Building Intelligent Systems. A sculpture of ochre data cubes, a blue ring around a red sphere, and a dark frame, standing on a drawn grid." width="100%">
</picture>

# Abira Wisnunggal

**AI Engineer.** Building Intelligent Systems.

[Portfolio](https://abirawisnunggal.pages.dev/) &nbsp;&nbsp; [LinkedIn](https://www.linkedin.com/in/abiwisnu) &nbsp;&nbsp; [All repositories](https://github.com/CodeByAbi?tab=repositories)

<br>

## 01 / PROFILE

I build LLM applications: systems that find the right context, reason over it, and return an answer through an API that other software can use. Most of my work is in retrieval-augmented generation, Text-to-SQL, and document processing, plus the backend that keeps them running. Behind that is a machine learning foundation in language, images, and tabular data.

I'm an AI Engineer Intern at Indonesia's National Research and Innovation Agency (BRIN) and a final-year Data Science student at Nusa Mandiri University. I judge a system by how the whole pipeline handles real input, not by whether a notebook ran once.

I'm working on sending each question to SQL, vector, or knowledge-graph search, whichever can answer it, and on test sets that show whether a change made the answers better or worse.

<details>
<summary><b>Experience</b></summary>
<br>

**AI Engineer Intern**, National Research and Innovation Agency (BRIN)<br>
Sep 2026 to present. Question answering over a bibliometrics database, with Text-to-SQL and query safeguards.

**Data Annotator**, Kupu ID<br>
Aug 2026 to Sep 2026. Ground-truth road labels for an autonomous driving project.

**Machine Learning Engineer Intern**, Nawa Darsana Technology (Nawatech)<br>
Oct 2025 to Feb 2026. DemoLabs AI Chatbot: retrieval, Text-to-SQL, async backend, and automated LLM evaluation.

**AI Chatbot Development Intern**, GAO Tek Inc. (remote)<br>
Oct 2025 to Jan 2026. Intent classification and semantic search for an LLM chatbot.

**Data Scientist Intern**, Home Credit Indonesia (remote)<br>
Sep 2025 to Nov 2025. Customer and operational data analysis in Python and SQL.

**Data Analyst**, PPM Al Faqih Mandiri<br>
Aug 2023 to Jun 2025. Looker Studio dashboards and a central reporting pipeline.

</details>

<details>
<summary><b>Competitions and certifications</b></summary>
<br>

**Competitions**

- Bronze Medal, Pesta Data Nasional x APTIKOM, 2025
- Top 160 of 448 teams, Satria Data preliminary stage, 2025
- Top 5, abstract competition, Agentic AI Hackathon, 2025
- Qualified scientific paper, Bank Indonesia, 2025
- 3rd place, International Invitational Contest of IoT Technology, 2023

**Certifications**

- Associate Data Scientist, BNSP (Indonesia's National Professional Certification Agency)
- Python Advanced, Skilvul
- Data Visualization, Dicoding Indonesia
- Intro to Data Analytics, RevoU

</details>

<br>

## 02 / CAPABILITIES

**Languages and data**<br>
Python, SQL, TypeScript, pandas, NumPy

**Machine learning**<br>
PyTorch, TensorFlow, Keras, scikit-learn, XGBoost, timm, OpenCV, YOLOv8

**Generative AI and LLM engineering**<br>
RAG, embeddings, Text-to-SQL, knowledge graphs, LLM evaluation with DeepEval, LangChain, Azure OpenAI, FAISS, Sentence Transformers

**Backend and APIs**<br>
FastAPI, Celery, RabbitMQ, Redis, Docker, SQLAlchemy, NestJS, Next.js, Prisma

**Databases**<br>
PostgreSQL, pgvector, MySQL, Supabase

**Visualization and analytics**<br>
Tableau, Looker Studio, Streamlit, Matplotlib, seaborn

<br>

## 03 / METHODOLOGY

The model is one stage of five. Most of the engineering is in what reaches it and what happens to its output.

<p>
<picture>
  <source media="(max-width: 600px)" srcset="./profile/diagrams/workflow-mobile.svg">
  <img src="./profile/diagrams/workflow.svg" alt="Five stages of an AI system, connected left to right. 1, data ingestion: documents, tables and images are extracted, cleaned and split into chunks. 2, knowledge and retrieval: chunks are embedded, and the ones nearest to a query become context. 3, intelligence: an LLM loops through reasoning and tools. 4, engineering: an API in front of a queue, workers and storage. 5, evaluation and operations: results above a threshold are deployed and monitored. Failed cases go back to retrieval." width="100%">
</picture>
</p>

These are the shapes from the sculpture at the top: a cube is data, a ring is retrieval, a sphere is the model, and a dark frame is the service around them.

<br>

## 04 / SELECTED WORK

<a href="https://github.com/CodeByAbi/DemoLabs-AI-Chatbot"><img src="./profile/projects/01-demolabs-ai-chatbot.png" alt="Illustration: jobs leave a queue and split between vector search over documents and Text-to-SQL over a database. Both paths meet at a language model, which returns an answer or a chart." width="100%"></a>

### DemoLabs AI Chatbot

Project 01, LLM systems. Built during my internship at Nawatech.

**Problem.** Some answers are written in documents and others have to be calculated from a database. One chat should handle both, and a language model should never be able to change the data.

**Approach.** The chatbot checks what kind of dataset a question is about. PDF and FAQ datasets go through vector search. SQL datasets go through Text-to-SQL, with similar past queries as examples.

**Architecture.** FastAPI puts each job on RabbitMQ, and Celery workers handle chat and embedding on separate queues, so slow steps do not hold up the API. PostgreSQL with pgvector stores the embeddings and Redis keeps the chat history.

**Implementation.** Generated SQL must be a `SELECT`, is checked for blocked keywords, and returns at most 100 rows. When a chart reads better than text, the generated plotting code is checked against a list of blocked modules and stopped after 30 seconds.

**Result.** 0.885 mean answer correctness on 60 test questions, scored by an LLM judge through DeepEval. The [evaluation report](https://github.com/CodeByAbi/DemoLabs-AI-Chatbot/blob/main/tests/accuracy/results/qna_accuracy_report_20251127_133757.xlsx) is in the repository.

`Python` `FastAPI` `Azure OpenAI` `pgvector` `Celery` `RabbitMQ` `Redis` `Docker`

[View the DemoLabs repository](https://github.com/CodeByAbi/DemoLabs-AI-Chatbot)

<br>

<a href="https://github.com/CodeByAbi/waste-image-classification"><img src="./profile/projects/02-waste-image-classification.png" alt="Illustration: one image of 384 by 384 pixels passes through five stacks, one per model, each with a different block held out for validation. It is then sorted into recyclable, electronic or organic." width="100%"></a>

### Waste Image Classification

Project 02, computer vision. Built for the Big Data Challenge at Satria Data 2026.

**Problem.** Sort photos of waste into recyclable, electronic, or organic. Electronic waste has less than a third as many training images as organic, so accuracy alone would hide mistakes on it.

**Approach.** Fine-tune one strong pretrained network, EfficientNetV2-L, and measure it with macro F1, which counts every class equally.

**Architecture.** Five models, each trained on four fifths of 26,527 images and validated on the remaining fifth. Their predictions are averaged for the final answer.

**Implementation.** MixUp, CutMix, and label smoothing reduce overfitting during training. At prediction time each model sees 20 variations of an image, which makes 100 passes per image.

**Result.** 98.12% mean validation macro F1 across the five folds, from 97.92% to 98.44%, using each fold's best epoch. The score on the competition's hidden test set is not available.

`PyTorch` `scikit-learn` `timm` `EfficientNetV2`

[View the waste classification repository](https://github.com/CodeByAbi/waste-image-classification)

<br>

<a href="https://github.com/CodeByAbi/Sentiment-Analysis-Market-Reviews"><img src="./profile/projects/03-indonesian-review-sentiment.png" alt="Illustration: 830 review bubbles pass through six cleaning frames and reach four bars of test F1. TF-IDF with Naive Bayes scores 0.917, word counts with Naive Bayes 0.906, TF-IDF with logistic regression 0.883, and word counts with logistic regression 0.851." width="100%"></a>

### Sentiment Analysis of Indonesian Marketplace Reviews

Project 03, natural language processing.

**Problem.** Indonesian marketplace reviews are full of slang and shortened words, so the same opinion is spelled many ways. The task is to label each review as positive or negative.

**Approach.** Clean the text first, then compare simple, explainable models before reaching for a large one: two ways of turning text into numbers, each with two classifiers.

**Architecture.** Six cleaning steps feed word counts or TF-IDF, then Naive Bayes or logistic regression.

**Implementation.** Slang is mapped to standard Indonesian and words are reduced to their stems with Sastrawi. Negations such as "tidak" (not) are kept, because removing them flips the meaning. The word features are learned from training data only.

**Result.** TF-IDF with Naive Bayes did best: 0.917 F1 and 92.2% accuracy on 166 held-out reviews, from a set of 830.

`Python` `scikit-learn` `NLTK` `Sastrawi` `pandas`

[View the sentiment analysis repository](https://github.com/CodeByAbi/Sentiment-Analysis-Market-Reviews)

<br>

<a href="https://github.com/CodeByAbi/Rainfall-Prediction-in-Australia"><img src="./profile/projects/04-rainfall-prediction.png" alt="Illustration: a row of daily rainfall columns feeds a network with layers of 16 and 8 units. It chooses between rain and no rain, which fills in tomorrow's column." width="100%"></a>

### Rainfall Prediction in Australia

Project 04, predictive modeling.

**Problem.** Predict whether it will rain tomorrow from today's weather-station readings. It stays dry on 78% of days, so a model that always says "no rain" already looks accurate.

**Approach.** Clean about ten years of observations, turn every reading into a number, and train a small neural network on the result.

**Architecture.** 113 inputs per day go into a Keras network with layers of 16 and 8 units, which returns the chance of rain.

**Implementation.** Missing readings are filled in, extreme values are capped, and categories such as station and wind direction are one-hot encoded across 145,460 station days.

**Result.** 85.8% accuracy on 29,092 test days, where always answering "no rain" would score 78.0%. It catches 54% of rainy days, so that is where it still needs work.

`TensorFlow` `Keras` `scikit-learn` `pandas`

[View the rainfall repository](https://github.com/CodeByAbi/Rainfall-Prediction-in-Australia)

<br>

## 05 / ACTIVITY

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/activity-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/activity-light.svg">
  <img src="./profile/activity-light.svg" alt="Weekly contributions over the last year, with totals, active days, longest streak and language share. Updated daily." width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/github-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/github-snake.svg">
  <img src="./profile/github-snake.svg" alt="Animated snake moving across the GitHub contribution graph" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/trophies-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/trophies-light.svg">
  <img src="./profile/trophies-light.svg" alt="GitHub trophies" width="480">
</picture>

<br>

## 06 / CONNECT

I'm looking for an AI engineering internship or junior role on a team that ships AI systems, and I'm open to freelance work. LinkedIn is the best place to reach me. My portfolio has more case studies and my CV.

**LinkedIn**<br>
[linkedin.com/in/abiwisnu](https://www.linkedin.com/in/abiwisnu)

**Portfolio**<br>
[abirawisnunggal.pages.dev](https://abirawisnunggal.pages.dev/)

**GitHub**<br>
[github.com/CodeByAbi](https://github.com/CodeByAbi)

**Instagram**<br>
[instagram.com/abiwisnu](https://www.instagram.com/abiwisnu)

<img src="https://komarev.com/ghpvc/?username=CodeByAbi&style=flat-square&label=Profile+views&color=E45745" alt="Profile views">
