"""
Script para iniciar FERONIS correctamente.
Corre esto en lugar de app.py cuando quieras reiniciar limpio.
"""
import os
import subprocess
import sys

print("=" * 50)
print("  FERONIS - Iniciando servidor")
print("=" * 50)

# Borrar BD vieja automáticamente
if os.path.exists('feronis.db'):
    os.remove('feronis.db')
    print("✅ Base de datos anterior eliminada")

# Borrar config vieja si existe
if os.path.exists('config.json'):
    os.remove('config.json')
    print("✅ Config anterior eliminada")

print("✅ Iniciando servidor...")
print()
print("  Tienda:    http://localhost:5000")
print("  Dashboard: http://localhost:5000/dashboard")
print("  Admin:     admin@feronis.com / admin123")
print()
print("  Para detener: Ctrl + C")
print("=" * 50)

# Iniciar app
import app
app.init_db()
app.app.run(debug=True, port=5000)
