# Gen AI - Text to Code

This chat assistant will Genrate terraform code for requested resources. It supported AWS/AZURE/GCP cloud providers.
To create this project follow the below steps:

1. Create lambda function and paste the code from text_to_code.py.
2. Update the timeout and IAM role of lambda
3. Now create a REST API with POST method.
4. After creating the method add below in integration request tab:
    { "prompt": $input.json('$.prompt') }
5. And finally deploy the API.
6. Now copy the invoke endpoint url and paste in streamlit_frontend.py file
7. Now create a simple frontend using streamlit using the code in simple_frontend.py. Commands to create frontend:
    - python -m venv venv (Create python env)
    - pip install streamlit (Installing streamlit)
    - streatmlit run simple_frontend.py