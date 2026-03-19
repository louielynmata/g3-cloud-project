import azure.functions as func
from dietfunction import dietfunction

app = func.FunctionApp()
app.register_functions(dietfunction)
