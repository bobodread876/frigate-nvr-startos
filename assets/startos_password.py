"""Keep bootstrap credentials out of the Frigate log."""
import json
import os
from tempfile import NamedTemporaryFile

def save_password(password):
    with NamedTemporaryFile(mode="w", dir="/bootstrap", delete=False) as temp:
        json.dump({"password": password}, temp)
    os.replace(temp.name, "/bootstrap/login.json")
