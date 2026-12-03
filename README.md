
# The Anatomy of an IPL Chase

CSE 478 – Foundations of Data Visualization

Team: Sreeram Sreedhar, Prithvi Sreenivas, Raghav Ramesh

## Overview
An interactive D3.js visualization project exploring when IPL run chases become difficult, using scoring pressure, wickets lost, and match outcomes.

## Visualizations
1. Line chart – seasonal chasing success
2. Scatterplot – required run rate vs. wickets
3. Heatmap – chasing success by match situation
4. Sankey diagram – progression of chase conditions
5. Chase Pulse – custom animated over-by-over visualization

## Dataset
Source: https://cricsheet.org/

We processed 1,243 IPL match JSON files and retained 1,195 matches after filtering. The processed CSV files are included in processed_data/.

The original JSON files are excluded from GitHub due to their size.

## Running the Project
Open the folder in VS Code and start Live Server on index.html.

The visualizations load data from processed_data/ and use D3.js through a CDN.

To regenerate the CSVs, download the original IPL JSON files from Cricsheet, place them in ipl_json/, and run:

python3 preprocess_data.py
