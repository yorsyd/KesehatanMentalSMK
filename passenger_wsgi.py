"""Passenger/WSGI entry point for cPanel hosting."""

import os
import sys


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Passenger sudah menjalankan aplikasi dengan virtualenv yang dipilih di cPanel.
# Jangan menyisipkan site-packages dari versi Python lain secara manual.
from app import app as application
