LANGUAGES = {
    "en": {
        "welcome": "Welcome back, Grant.",
        "home_sub": "Alice.exe is running.",
        "settings": "Settings",
        "scan_folder": "Scan Folder",
        "activity_log": "Activity Log",
        "exit": "Exit",
        "language": "Language",
        "startup": "Launch on startup",
        "save": "Save"
    },
    "es": {
        "welcome": "Bienvenido de nuevo, Grant.",
        "home_sub": "Alice.exe está en ejecución.",
        "settings": "Configuración",
        "scan_folder": "Escanear carpeta",
        "activity_log": "Registro de actividad",
        "exit": "Salir",
        "language": "Idioma",
        "startup": "Iniciar con Windows",
        "save": "Guardar"
    }
}

_current_lang = "en"

def set_language(lang):
    global _current_lang
    _current_lang = lang

def tr(key):
    return LANGUAGES[_current_lang].get(key, key)
