---
layout: archive
title: "Portfolio"
permalink: /portfolio/
author_profile: true
---

A selection of projects in machine learning, causal inference and data engineering. Most link to their code on [GitHub](https://github.com/caratliff); my running projects feed the [Strava dashboard](/strava/).

## Machine Learning
* Model-Based Approach to Workout Classification ([Dashboard](https://caratliff.github.io/strava/) // [Code](https://github.com/caratliff/ml-run-workout-classification))
  * Clustered 736 Strava runs into five workout types with k-means and Gaussian mixtures, using features scaled to my own recent pace and effort.
  * Trained a workout-type classifier (96.6% cross-validated accuracy) and a race detector (average precision 0.33, about 9x the base rate) using race-calendar labels.
  * Published an interactive dashboard of five years of training: monthly mileage, workout mix, race log and personal bests.

* Marathon Finish Predictor ([Code](https://github.com/caratliff/ml-marathon-finish-predictor))
  * Predicts marathon finish times from 4 weeks of training (10.6 min average error vs. 18.7 for a naive baseline) and from the halfway split (4.5 min vs. 6.7 for Riegel's formula), using repeated cross-validation.
  * Found and removed target leakage in the original model, which had made its error look like 5 minutes.
  * Served as a Flask web app and JSON API in Docker, with tests and CI that builds and smoke-tests the container.

* Model-Based Approach to Music Genre Assignment ([Code](https://github.com/caratliff/ml-genre-assignment) // [Report](https://github.com/caratliff/ml-genre-assignment/blob/eab46e3da7036a43c03bd4c8f01fd372309c5079/30_docs/ML-final-report.pdf) // [Presentation](https://github.com/caratliff/ml-genre-assignment/blob/eab46e3da7036a43c03bd4c8f01fd372309c5079/30_docs/presentation.pdf))
  * Developed machine learning models for music genre classification using Spotify data, improving genre assignment accuracy.

## Capstone: Duke MIDS
* Arria Boost: Sports Analytics Data Storytelling ([Report](https://github.com/caratliff/caratliff.github.io/blob/fc85bc2e2ff14e3e9d81bf228a170aaefb8ee2fd/files/boost_report.pdf))
  * Engineered a probabilistic machine learning model for NCAA Division I soccer rankings, surpassing professional soccer baseline predictions by 5%.
  * Validated model adaptability and enhancement across seasons through continuous learning.
  * Created a dynamic, user-interactive dashboard for real-time analytics, enhancing decision-making with comprehensive team performance insights.
  * Achieved 83.3% accuracy in men’s team field predictions by modeling match draws and tournament projections, outperforming FIFA rankings in predictive accuracy.
  * Feature Engineering, Statistical Machine Learning Modeling, Data Visualization and Pipeline Automation.

## Causal Inference
* The Legacy of the Taliban on Female Education in Pakistan ([Code](https://github.com/caratliff/Impact-of-Taliban-on-Female-Education) // [Report](https://github.com/caratliff/Impact-of-Taliban-on-Female-Education/blob/29207a3302023d0cef9228e36106e7ee5742a3aa/40-docs/701-final-report.pdf))
  * Investigated Taliban’s impact on female education through causal inference, revealing complex effects on school enrollment rates.

## Cloud Data Engineering and ML Services
* Strava Microservice: FastAPI Data Engineering API on AWS ([Code](https://github.com/caratliff/data-engineering-strava-api))
  * Developed a FastAPI microservice to deliver performance data visualizations via JSON, integrated CI/CD with GitHub Actions for seamless deployment on AWS.

* Strava CLI ([Code](https://github.com/caratliff/strava-cli))
  * Crafted a Python CLI for Strava activity data, utilizing Click for user-friendly interaction.

* Stroke Predictor Microservice ([Code](https://github.com/caratliff/ml-stroke-predictor))
  * Created a Flask and sklearn application predicting stroke likelihood, containerized with Docker for easy deployment.
 
* Product Recommendation Engine

## Statistical Modeling
* StockX Sneaker Analysis ([Code](https://github.com/caratliff/stockx-sneaker-stats))
  * Analyzed StockX 2019 data to identify factors influencing sneaker resale value, using R for multiple linear regression, highlighting significant variables affecting "hype value." 
* Job Training on Wages Analysis ([Code](https://github.com/caratliff/job-training-wages))
  * Employed logistic regression to evaluate the impact of job training on wage increases, demonstrating higher likelihoods of wage improvements with training.

## Duke Data Plus
* Plus Explorations Project
  * Led a team in analyzing Data+, Code+, and CS+ program data over 8 years, enhancing decision-making and program efficacy with a comprehensive dashboard.

## Mobile Application Development
* Mobile Passport ([Code](https://github.com/caratliff/mobile-passport))
  * Developed mobile applications enhancing visitor experiences in NC state parks

* Duke Roster ([Code](https://github.com/caratliff/mobile-application-development))
  * Developed a mobile application that presents information about students within a course taken at Duke University.

## Algorithmic Trading
* Powerful Pairs Trading
  * Applied K-Means Clustering for strategic pairs trading across sectors, demonstrating a novel approach to algorithmic trading.
