FROM public.ecr.aws/lambda/python:3.12

# Copy requirements and install dependencies
COPY requirements.txt ${LAMBDA_TASK_ROOT}
RUN pip install -r requirements.txt

# Copy your handler code
COPY app.py ${LAMBDA_TASK_ROOT}

# Set the CMD to your file_name.function_name
CMD [ "app.handler" ]
