def argsAndKwargs(*args,**kwargs):
    print(args,kwargs)

def namedArgs(arg0,arg1=None,arg2=None,*args,**kwargs):#add **kwargs to absorb any extra keyword args
    print(arg0,arg1,arg2)


#pass to args
argsAndKwargs({'a':0,'b':0})
#pass to kwargs
argsAndKwargs(params={'a':0,'b':0})
#
namedArgs(1,**{'arg3':25,'arg1':26,'arg2':27})


class Base:
    def func(**kwargs):
        pass

class A(Base):
    def func(self,arg0=None,**kwargs):
        print(arg0,kwargs)


a = A()
a.func(**{'arg0':1,'arg1':2})