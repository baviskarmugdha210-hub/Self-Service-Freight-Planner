# UC6 – Self-Service Freight Planner Cockpit
The Self-Service Freight Planner Cockpit is a Streamlit-based application that helps logistics planners monitor shipments, identify delivery risks, compare carriers, and evaluate different planning scenarios. It provides quick insights to support faster and more informed freight decisions.

## Project Structure
Self-Service Freight Planner/
├── data/
│   ├── shipments.csv
│   └── carriers.csv
├── app.py
├── generate_data.py
├── requirements.txt
└── README.md

## Installation and Execution
Install the required libraries:
```bash
py -3.13 -m pip install -r requirements.txt
```
Generate the datasets (if required):
```bash
py -3.13 generate_data.py
```
Run the application:
```bash
py -3.13 -m streamlit run app.py
```