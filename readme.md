<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/hero-light.svg">
  <img src="./profile/hero-light.svg" alt="Abira Wisnunggal, AI Engineer" width="100%">
</picture>

<br>

[Portfolio](https://abirawisnunggal.pages.dev/) &nbsp;&nbsp; [LinkedIn](https://www.linkedin.com/in/abiwisnu) &nbsp;&nbsp; [Instagram](https://www.instagram.com/abiwisnu)

## About me

I build LLM applications: systems that find the right context, reason over it, and return an answer through an API that other software can use. Most of my work is in retrieval, Text-to-SQL, and document processing, plus the backend that keeps them running.

I'm an AI Engineer Intern at Indonesia's National Research and Innovation Agency (BRIN) and a final-year Data Science student at Nusa Mandiri University. I judge a system by how the whole pipeline handles real input, not by whether a notebook ran once.

## Current focus

- **Question answering over structured data.** Sending each question to SQL, vector, or knowledge-graph search, whichever can answer it.
- **Evaluation.** Test sets and regression checks that show whether a change to retrieval or a prompt made answers better or worse.
- **MLOps and LLMOps.** Still learning: experiment tracking, monitoring, and reproducible deployments.

## How I approach AI systems

The model is one stage of five. Most of the engineering is in what reaches it and what happens to its output.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/pipeline-light.svg">
  <img src="./profile/pipeline-light.svg" alt="Five stages of an AI system. 1, data ingestion: documents, tables and images are extracted into chunks. 2, knowledge and retrieval: chunks are embedded and the nearest ones to a query become context. 3, intelligence: an LLM loops through reasoning and tools. 4, engineering: an API in front of a queue, workers and storage. 5, evaluation and operations: output is tested against a threshold, then deployed or sent back to retrieval." width="100%">
</picture>

## Featured projects

### [DemoLabs AI Chatbot](https://github.com/CodeByAbi/DemoLabs-AI-Chatbot)

A chat backend that answers from documents or from a database. PDF and FAQ datasets go through vector retrieval. SQL datasets go through Text-to-SQL, using similar past queries as examples and allowing only `SELECT` statements. When a result is easier to read as a chart, it draws one. Celery workers handle the slow steps so the API stays responsive. Built during my internship at Nawatech.

`Python` `FastAPI` `pgvector` `Azure OpenAI` `Celery` `RabbitMQ` `Redis` `Docker`

### More work

| Project | What it does | Built with |
| :-- | :-- | :-- |
| [Traffic Monitoring System](https://github.com/CodeByAbi/Traffic-Monitoring-System) | Detects vehicles in video and keeps one ID per vehicle across frames, so each is counted once. Builds on an [open-source project by Hassi34](https://github.com/Hassi34/traffic-monitoring-yolov8). | YOLOv8, DeepSORT, OpenCV |
| [Rainfall Prediction in Australia](https://github.com/CodeByAbi/Rainfall-Prediction-in-Australia) | Predicts next-day rain from about ten years of weather-station data, from cleaning and feature engineering to a neural network and its evaluation. | TensorFlow, Keras, pandas |
| [Nuxio](https://github.com/CodeByAbi/Nuxio) | A financial planning workspace that forecasts balances and uses an AI assistant to explain them. In progress: the design is documented and the app is at an early stage. | TypeScript, Next.js, Supabase |

[All repositories](https://github.com/CodeByAbi?tab=repositories)

## Experience

| Role | Organization | Period |
| :-- | :-- | :-- |
| **AI Engineer Intern**<br>Question answering over a bibliometrics database, with Text-to-SQL and query safeguards | National Research and Innovation Agency (BRIN) | Sep 2026 to present |
| **Data Annotator**<br>Ground-truth road labels for an autonomous driving project | Kupu ID | Aug 2026 to Sep 2026 |
| **Machine Learning Engineer Intern**<br>DemoLabs AI Chatbot: retrieval, Text-to-SQL, async backend, and automated LLM evaluation | Nawa Darsana Technology (Nawatech) | Oct 2025 to Feb 2026 |
| **AI Chatbot Development Intern**<br>Intent classification and semantic search for an LLM chatbot | GAO Tek Inc. (remote) | Oct 2025 to Jan 2026 |
| **Data Scientist Intern**<br>Customer and operational data analysis in Python and SQL | Home Credit Indonesia (remote) | Sep 2025 to Nov 2025 |
| **Data Analyst**<br>Looker Studio dashboards and a central reporting pipeline | PPM Al Faqih Mandiri | Aug 2023 to Jun 2025 |

## Technical stack

| | |
| :-- | :-- |
| **LLM systems** | LLM, RAG, Embeddings, Vector Databases, Text-to-SQL, OCR, Document AI, LLM Evaluation, LangChain, LangGraph, LlamaIndex |
| **Machine learning** | Python, PyTorch, TensorFlow, Keras, scikit-learn, Pandas, NumPy, SciPy |
| **Backend and data** | FastAPI, PostgreSQL, pgvector, MySQL, MongoDB, Redis, RabbitMQ, Elasticsearch, Docker |
| **Tracking and visualization** | MLflow, Streamlit, Matplotlib |
| **Web** | TypeScript, Node.js, Express.js, Next.js, Tailwind CSS, Prisma |
| **Cloud and tooling** | AWS, Google Cloud, Vercel, Git, GitHub, Bitbucket |

## Achievements and certifications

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

## GitHub activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/activity-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/activity-light.svg">
  <img src="./profile/activity-light.svg" alt="Weekly contributions over the last year, with totals, active days, longest streak and language share. Updated daily." width="100%">
</picture>

<br><br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/github-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/github-snake.svg">
  <img src="./profile/github-snake.svg" alt="Animated snake moving across the GitHub contribution graph" width="100%">
</picture>

<br><br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/trophies-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./profile/trophies-light.svg">
  <img src="./profile/trophies-light.svg" alt="GitHub trophies" width="560">
</picture>

## What I'm building toward

AI systems I can own from raw data to production: the retrieval and the model, the service around them, and the evaluation that shows they still work after a change. My next step is an AI engineering internship or junior role on a team that ships them.

## Get in touch

I'm open to AI engineering roles and freelance work. The quickest way to reach me is [LinkedIn](https://www.linkedin.com/in/abiwisnu). My [portfolio](https://abirawisnunggal.pages.dev/) has case studies and my CV.

<img src="https://komarev.com/ghpvc/?username=CodeByAbi&style=flat-square&label=Profile+views&color=555555" alt="Profile views">
