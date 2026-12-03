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
  * Replaced Spotify's 6,000+ inconsistent genre tags with data-driven genres by clustering tracks on audio features, comparing DBSCAN, k-means and Gaussian mixtures and choosing k-means (k=5) on Davies-Bouldin and silhouette scores.
  * Trained a supervised classifier on the new genre labels that assigns unseen tracks to a genre with 99.1% accuracy.

## Capstone: Duke MIDS
* Arria Boost: Sports Analytics Data Storytelling ([Report](https://github.com/caratliff/caratliff.github.io/blob/fc85bc2e2ff14e3e9d81bf228a170aaefb8ee2fd/files/boost_report.pdf))
  * Built a probabilistic rating model for NCAA Division I soccer in which each team's rating reads as its expected goal margin against an average team, modeling draws, adjusted margin of victory and home advantage.
  * Beat a FIFA-style ranking baseline on both three-way match-outcome accuracy and Brier score.
  * Projected the 2021 NCAA tournament fields: 56 of 64 women's teams (87.5%) and 40 of 48 men's teams (83.3%), and picked 71% of women's conference champions.
  * Delivered an interactive dashboard of team ratings and match projections (Python, R, JavaScript).

## Causal Inference
* The Legacy of the Taliban on Female Education in Pakistan ([Code](https://github.com/caratliff/Impact-of-Taliban-on-Female-Education) // [Report](https://github.com/caratliff/Impact-of-Taliban-on-Female-Education/blob/29207a3302023d0cef9228e36106e7ee5742a3aa/40-docs/701-final-report.pdf))
  * Estimated the effect of Taliban (TTP) influence on girls' school enrollment across 20 affected districts in Pakistan, using difference-in-differences with district and year fixed effects on 2004–2020 PSLM household survey data.
  * Found a negative but not statistically significant effect (p = 0.08), and documented how data gaps limit the conclusions.

## Cloud Data Engineering and ML Services
* Strava Microservice: FastAPI Data Engineering API on AWS ([Code](https://github.com/caratliff/data-engineering-strava-api))
  * Built a FastAPI service that pulls my Strava activity data and returns summaries and charts as JSON, deployed with GitHub Actions CI/CD.

* Strava CLI ([Code](https://github.com/caratliff/strava-cli))
  * Built a command-line tool (Click) for querying and summarizing Strava activities from the terminal.

* Stroke Predictor Microservice ([Code](https://github.com/caratliff/ml-stroke-predictor))
  * Built a Flask and scikit-learn service that predicts stroke risk from patient health data with a random-forest model, containerized with Docker and load-tested with Locust.
 
* Product Recommendation Engine

## Statistical Modeling
* StockX Sneaker Analysis ([Code](https://github.com/caratliff/stockx-sneaker-stats))
  * Modeled resale premium (resale minus retail price) across about 100,000 Yeezy and Off-White sales from StockX's 2019 data, using multiple linear regression in R with stepwise AIC/BIC selection.
  * Found brand line, shoe size and days since release drive the premium: Off-White resold higher than Yeezy, sizes 15–17 carried the largest markup, and California and New York were the top buying states (19% and 17% of sales).
* Job Training on Wages Analysis ([Code](https://github.com/caratliff/job-training-wages))
  * Analyzed the LaLonde National Supported Work experiment with linear and logistic regression to estimate whether job training raised participants' 1978 earnings and their odds of a wage increase.

## Duke Data Plus
* Plus Explorations Project
  * Led a team building a Python pipeline that cleans and merges five years of applicant data for Duke's Data+, Code+ and CS+ programs, pulling Code+ applications from the Qualtrics API and scraping transcript PDFs.
  * Built a Streamlit and Plotly dashboard for program staff to explore applicant pools across programs.

## Mobile Application Development
* Mobile Passport ([Code](https://github.com/caratliff/mobile-passport))
  * Built, with one teammate, an iOS app replacing the paper NC State Parks passport: a map of visited and unvisited parks, a landmark compass, QR check-ins and progress tracking, with CI/CD through Xcode Cloud and TestFlight.

* Duke Roster ([Code](https://github.com/caratliff/mobile-application-development))
  * Developed a mobile application that presents information about students within a course taken at Duke University.

## Algorithmic Trading
* Powerful Pairs Trading
  * Built the k-means clustering step for a five-person team, grouping stocks into candidate pairs from PCA of 200-day returns before testing each pair for cointegration.
  * The strategy traded spreads with Ornstein-Uhlenbeck entry and exit thresholds and news-sentiment risk controls on QuantConnect: 16.0% return, Sharpe 1.14 and 3.1% max drawdown in the 2017–2021 backtest, and Sharpe 2.58 out of sample in Q1 2023 vs. 1.38 for traditional pairs trading.
