# Task 3 Explanation

For the task 3, i used Azurite to simulate Azure blob storage locally instead of using real Azure cloud resources. I ran Azurite inside Docker, which created a local storage emulator on my machine. i connected it to azurite storage explorer and uploaded the CSV file into a container - datasets. This made it possible to work with blob storage in a way that seems like Azure but is all local.

To simulate a serverless function, i wrote a python script (lambda_function.py) that connects to blob storage using the azure blob SDK.The script downloads the file, processes the data with pandas to calculate all the results and save them to a JSON file. Since Azurite does not support real event triggers like functions in the cloud, the script gets run manually after uploading to simulate a function being triggered.

- Rocky McGoey
