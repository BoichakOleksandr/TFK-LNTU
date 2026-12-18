from decorator import remove_spaces

@remove_spaces
def get_text():
    return "Hello World! Python is awesome!"

print(get_text())