from project import create_app

# Invocamos la fábrica de la aplicación
app = create_app()

if __name__ == '__main__':
    # Ejecutamos la aplicación en modo desarrollo para ver errores en tiempo real
    app.run(debug=True)