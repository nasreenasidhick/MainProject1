def decorator_fun(fun):
    def wrapper(a,b):
        if a<b:
            a,b=b,a
        return fun(a,b)
    return wrapper

@decorator_fun
def sub(a,b):
    # if a<b:
    #     a,b=b,a
    return a-b
print(sub(5,10))
print(sub(10,5))



@decorator_fun
def div(a,b):
    return a/b
print(div(5,10))
print(div(10,5))