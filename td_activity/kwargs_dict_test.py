def argsAndKwargs(*args,**kwargs):
    print(args,kwargs)

def namedArgs(arg0,arg1=None,arg2=None):
    print(arg0,arg1,arg2)


#pass to args
argsAndKwargs({'a':0,'b':0})
#pass to kwargs
argsAndKwargs(params={'a':0,'b':0})
#
namedArgs(**{'arg0':25,'arg1':26,'arg2':27})
