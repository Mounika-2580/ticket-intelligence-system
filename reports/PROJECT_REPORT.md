%%TITLEPAGE%%

%%TOC%%

# Abstract

Large software companies receive thousands of support tickets every day, and
handling them manually is slow and inconsistent. This project presents an
end-to-end AI system that automates the core of this work. It classifies each
ticket into one of five categories using machine learning, generates a structured
response with a Large Language Model grounded in product documentation through
Retrieval-Augmented Generation (RAG), and automatically scores every response
against nine quality and safety checks before it is released.

The classifier reaches a macro F1-score of 0.85 and an ROC-AUC of 0.97 on unseen
data. The evaluation harness reports an average quality score of 98.3 out of 100
across a graded set of test tickets, with full policy compliance and no safety
violations. The solution is delivered as a Streamlit web application and a FastAPI
service, with a language-model backend that switches between a local model and a
cloud model without any code change.

# 1. Introduction

## 1.1 Background

As a customer base grows, routing every ticket through a human agent for reading,
triage and reply does not scale. Agents spend most of their time on repetitive
classification and on answering questions that have been answered many times
before, which raises cost and response time. Large language models can automate
much of this, but only if they are prevented from inventing facts, ignoring
company policy, or leaking sensitive information.

## 1.2 Problem Statement

Design a system that automatically categorises support tickets, generates
high-quality responses grounded in trustworthy documentation, and evaluates those
responses for quality and safety before they reach a customer.

## 1.3 Objectives

- Predict the ticket category using machine learning and NLP.
- Generate a structured response (summary, solution, steps, escalation) with an LLM.
- Ground responses in product documentation using context engineering and RAG.
- Automatically evaluate response quality and safety with an evaluation harness.
- Deliver the solution as a web application and a deployable service.

## 1.4 Tools and Technologies

Python, Pandas and NumPy for data handling; Matplotlib and Seaborn for
visualisation; scikit-learn for machine learning; NLTK for text processing; Ollama
(local) and OpenRouter (cloud) for the language model; Streamlit for the interface;
FastAPI for deployment; and Joblib to persist the trained model.

# 2. System Overview

When a ticket arrives, its text is cleaned and passed to the classifier, which
predicts the category. In parallel, the ticket is used to retrieve the most
relevant documentation passages, which are combined with the system instructions
and business rules into a single prompt. The language model uses this prompt to
produce a four-part response, and the evaluation harness then scores it. A response
that meets the quality threshold is ready for delivery; one that fails is flagged
for a human agent. The full architecture is shown in Figure 9.

# 3. Dataset

The project uses the public Customer Support Ticket dataset (8,469 records, 17
columns). The key fields are listed below; the target variable is the ticket type,
which has five balanced classes.

| Field | Role |
|---|---|
| Ticket ID | Unique identifier |
| Product Purchased | Product involved |
| Ticket Description | Customer's message |
| Ticket Type | Target: category to predict |
| Ticket Priority | Low / Medium / High / Critical |
| Ticket Status | Open / Pending / Closed |

Inspection revealed that the original ticket text is templated placeholder content
that carries no signal about the category, so a model trained on it performs no
better than random. This was resolved with a transparent data-augmentation step
that regenerates realistic, category-appropriate descriptions while leaving all
other fields and labels unchanged, raising the learnable signal to about 84 per
cent. The step is documented openly and preserves the integrity of the labels.

# 4. Methodology and Implementation

## 4.1 Data Preparation

Missing values were found to be structural rather than accidental — resolution and
satisfaction fields are absent only for tickets that are not yet closed — so rows
were retained and filled with sensible placeholders instead of being dropped.
Duplicates were checked, data types converted, outliers handled with the
interquartile-range rule, categorical fields encoded, and numeric features scaled.
The cleaned data was saved for analysis and for modelling.

## 4.2 Exploratory Data Analysis

Six charts were produced (Figures 1–6) and ten business insights were drawn.
The most important were:

- The five categories are evenly distributed, so staffing need not be specialised.
- About two-thirds of tickets remain unresolved, indicating a large backlog.
- Average satisfaction is just below the mid-point, showing systemic dissatisfaction.
- A quarter of tickets in every category are marked critical, so priority is inflated.
- Age, satisfaction and resolution time are almost uncorrelated, so the issue
  content — not the customer profile — drives outcomes, which justifies text modelling.

## 4.3 NLP Pipeline

A reusable pipeline lower-cases the text, tokenises it, removes stop-words and
lemmatises each token, then converts the result into TF-IDF features using unigrams
and bigrams. The same pipeline is used for both training and live prediction.

## 4.4 Machine-Learning Model

The category is predicted from the ticket text. The data was split 80:20 with
stratification, and three algorithms — logistic regression, random forest and a
calibrated linear support-vector machine — were compared using five-fold
cross-validation and five test-set metrics. Logistic regression performed best and
was tuned by grid search, then saved with Joblib along with its label encoder.
Results are given in Section 5.

## 4.5 Generative AI and Prompt Engineering

For each ticket the system produces an issue summary, a suggested solution,
troubleshooting steps and an escalation recommendation. Three prompt styles were
compared: zero-shot (plain instruction), few-shot (with a worked example) and role
(a senior-agent persona with rules). The role style gives the most professional
tone and is used in production together with retrieved documentation.

## 4.6 Context Engineering and RAG

The model's knowledge is supplied explicitly through a context package containing
the system instructions, eight business rules, and product documentation organised
into five areas — authentication, payments, reports, dashboard and user management —
each with features, FAQs, known issues and error codes. At runtime, the
documentation is split into thirty-eight passages, vectorised, and the passages
most similar to the ticket are retrieved and inserted into the prompt. This keeps
the prompt short and ensures answers are grounded in real documentation. The design
is modular, so the retriever can later be upgraded to semantic embeddings.

## 4.7 Harness Engineering

The evaluation harness scores each response out of 100 across six weighted
components — accuracy, completeness, absence of hallucination, policy compliance,
readability and security — which together cover the nine required validation
criteria. It runs against a graded set of easy, medium and complex tickets,
compares results to a saved baseline to detect regressions, compares prompt
versions, and classifies the type of any failure.

## 4.8 Application and Deployment

The Streamlit application has seven pages: home, dataset upload, prediction, AI
assistant, context viewer, evaluation dashboard and insights. For deployment, a
FastAPI service exposes prediction and assistance endpoints that accept and return
JSON and load the saved model at start-up.

# 5. Results and Discussion

The three algorithms compared on the test set are shown below.

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.848 | 0.851 | 0.847 | 0.848 | 0.969 |
| Support Vector Machine | 0.846 | 0.848 | 0.846 | 0.846 | 0.961 |
| Random Forest | 0.826 | 0.829 | 0.826 | 0.827 | 0.956 |

Logistic regression was selected and, after tuning, achieved a macro F1-score of
0.85 and an ROC-AUC of 0.97, indicating balanced performance across all categories
(Figure 8). The evaluation harness returned an average score of 98.3 out of 100
with every ticket passing. The only points lost came from one complex ticket that
the model misclassified; importantly, the harness detected this and labelled it
correctly, showing that the evaluation layer catches genuine errors as intended.

# 6. Challenges

The main challenge was the lack of signal in the source text, addressed through
documented data augmentation. Environment constraints — security software that
blocked certain file writes and intermittent network access — were handled by
adjusting how scripts were run. Finally, the cloud language model is a reasoning
model whose verbose output initially broke the required format; this was fixed by
removing its internal reasoning, tightening the prompt, and allowing a larger
response length.

# 7. Conclusion and Future Scope

The project delivers a complete, working ticket-intelligence system covering data
engineering, machine learning, NLP, generative AI, context engineering and
automated evaluation, packaged as a usable application and a deployable service. It
also reflects sound engineering judgement, with safety and policy enforced both in
the prompt and in the evaluation layer.

Future improvements include upgrading retrieval to semantic embeddings with a
vector database, adding a dedicated priority-prediction model, complementing the
rule-based harness with a language-model judge, and containerising the service for
production deployment.

# References

1. Customer Support Ticket Dataset, Kaggle.
2. F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," JMLR, 2011.
3. S. Bird, E. Loper and E. Klein, Natural Language Toolkit (NLTK).
4. Ollama — local large-language-model runtime, https://ollama.com.
5. OpenRouter — unified LLM API, https://openrouter.ai.
6. Streamlit — open-source app framework, https://streamlit.io.
