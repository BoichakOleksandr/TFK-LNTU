def remove_spaces(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result.replace(" ", "")

    return wrapper