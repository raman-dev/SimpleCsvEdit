import csv 
import sys 
import argparse
from pathlib import Path
from dataclasses import dataclass
import re

from actions import OpHandler,PrependHandler,MapHandler, SimplifyHandler, StripHandler

#rename vendor names  for accountactivity csv from TD BANK
"""
    example:
        tim hortons #23 -> tim hortons
        mcdonald's #54 -> mcdonald's 

        also support renaming vendor names to something else

        vendor_x -> vendor_y

        create suffix prefix maps?
        
        
        csv_edit -f fname -rin -ridx 0 -r "colValues"
        csv_edit -f fname -prepend -r "colValues"
        csv_edit -f fname -trunc 
        csv_edit -f fname -map -cname vendor --regIn "TIM HORTONS*" "TIM HORTONS"
        csv_edit -f fname -map -cname vendor --regIn "MCDONALD'S*" "MCDONALD'S"
        csv_edit -f fname -map -cname vendor -rin "ENDZIN*" "BET365"
        csv_edit -f fname -map -cname vendor -rin "BET365"

"""
# print(f'Num args {len(sys.argv)}')
# print(f'Script name: {sys.argv[0]}')
# print(f'Arguments: {sys.argv[1:]}')

parser = argparse.ArgumentParser(
    prog="SimpleCsvEdit",
    description="Simple edits on a csv row insertion or value edit based on regex condition")

parser.add_argument('-f','--filename',required=True,type=str)
parser.add_argument('-rin','-regIn','--regexIn',type=str)
parser.add_argument('-pre','--prefix',type=str)#match prefix
parser.add_argument('-c','--char',type=str)
parser.add_argument('-out','--output',type=str) 
parser.add_argument('-repl','--replace',type=str)
#function flag no args
# parser.add_argument('-map',action='store_true')
# parser.add_argument('-prepend',action='store_true')
# parser.add_argument('-pop',action='store_true')
# parser.add_argument('-trunc',action='store_true')
parser.add_argument('-func',choices=['map','prepend','pop','trunc','simplify','strip'],required=True)

#row col args
parser.add_argument('-ri','-ridx','--rowIndex',type=int)
parser.add_argument('-rv','-rvals','--rowValues',action='extend',nargs="*")
#no way to know really unless we know something about the data first
parser.add_argument('-cn','-cname','--colName',type=str)
parser.add_argument('-ci','-cidx','--colIndex',type=int)

@dataclass
class Operation:
    filename:str = None
    func:str = None
    
    regexIn:str = None

    rowIndex:int  = -1
    colIndex:int = -1
    colName: str = None

    rowValues: list = None
    prefix:str = None
    output:str = None
    replace:str = None
    char:str =None

op = Operation()
parser.parse_args(namespace=op)

# print(f'args => {op}')
p = Path(op.filename)

if not p.is_file():
    print ("Not a valid filepath")


#perform the operation
#validate all required params available for particular op

class OpDelegator:
    """docstring for OpDelegator."""
    def __init__(self):
        self.handlerMap = {}

    def register(self,handler: OpHandler):
        if handler is None or not isinstance(handler,OpHandler):
            raise ValueError(f"Handler is of type {type(handler)}, Handler cannot be None and must be of type OpHandler")
        self.handlerMap[handler.name] = handler

    def delegate(self,op: Operation):
        if not op.func in self.handlerMap:
            raise LookupError(f"No handler for function: {op.func}")

        kwargs=vars(op)
        # print(kwargs)
        self.handlerMap[op.func].validate(**kwargs)
        self.handlerMap[op.func].handle(op)

delegator = OpDelegator()
delegator.register(MapHandler("map"))
delegator.register(PrependHandler("prepend"))
delegator.register(SimplifyHandler("simplify"))
delegator.register(StripHandler("strip"))

delegator.delegate(op)

"""
    better solution?
    
    trie?

    food basics      _f

    tim hortons #43  _f
                #99  _f

    mcdonald s  #948 _f

    simplify 
    multispace to single space separations

    food basics _f
    tim hortons #43 _f
    mcdonald s #948 _f

    mid or suffix #xyz is non identifying information remove from all col values
    suffix likely #_c is non identifying information remove from all values
    

"""