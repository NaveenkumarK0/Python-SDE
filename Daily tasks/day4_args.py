def details(*args, **kwargs):
    print(args)
    print(kwargs)

courses = ['Python', 'Math']
info = {'name': 'Naveen', 'age': 24}

# details(*courses, **info)

# details('Java', 'C++', name='kumar', age=24)



def my_function(a, b, /, *, c, d):
    return a + b + c + d

print(my_function(10, 20, c=30, d=40)) 
# my_function(a=10, b=20, c=30, d=40)  # error
# my_function(10, 20, 30, 40)          # error



def connect(*, host, port):
    print(host, port)
# connect(host="localhost", port=8000)
