setup:
	python -m venv .venv
	.\.venv\Scripts\python.exe -m pip install --upgrade pip
	.\.venv\Scripts\python.exe -m pip install -r requirements.txt
	.\.venv\Scripts\python.exe -m ipykernel install --user --name churn-pipeline --display-name "Python (Churn Pipeline)"

notebook:
	.\.venv\Scripts\jupyter.exe notebook Customer_Churn_Pipeline.ipynb

voila:
	.\.venv\Scripts\voila.exe Customer_Churn_Pipeline.ipynb --port 8866

app:
	.\run_app.ps1

test:
	.\test_project.ps1
