from functools import wraps


def confirm_operation(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        result = function(*args, **kwargs)
        print(f"Операция выполнена: {function.__name__}")
        return result

    return wrapper
