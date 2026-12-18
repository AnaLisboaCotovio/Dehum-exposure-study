# Dehumanisation & Offensiveness Annotation Task - Webtracking data

This repository contains the code for the two annotations tasks on dehumanising and offensive content present in webtracking data.

## How to run the annotation tasks

You might want to create a new virtual environment for running the annotation tasks. For this, run the following two lines of code in your terminal:

```python
python -m venv test_env
test_env\Scripts\activate
```

It is, then, necessary to install the modified potato annotation tool. You may do so using the following two commands:

```python
cd annotation_task
pip install -e ./potato-annotation
```

After installing the modified potato annotation tool, you can run the annotation tasks using the following command:

```python
potato start <name of task folder>
e.g. potato start explicit_webtracking_full-ann_run1
```

Following this you will be asked to choose a configurations file. You should select the *general_config.yaml* file. 

To access the annotation interface, open your web browser and navigate to 
- `http://localhost:8000/?PROLIFIC_PID=test` for the explicit task
- `http://localhost:8001/?PROLIFIC_PID=test` for the implicit task.