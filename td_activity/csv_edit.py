import csv 
import sys 
import argparse
from pathlib import Path
from dataclasses import dataclass
import re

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
parser.add_argument('-rout','-regOut','--regexOut',type=str)
parser.add_argument('-pre','--prefix',type=str)#match prefix
parser.add_argument('-out','--output',type=str) 
#function flag no args
# parser.add_argument('-map',action='store_true')
# parser.add_argument('-prepend',action='store_true')
# parser.add_argument('-pop',action='store_true')
# parser.add_argument('-trunc',action='store_true')
parser.add_argument('-func',choices=['map','prepend','pop','trunc'],required=True)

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
    regexOut:str = None

    rowIndex:int  = -1
    colIndex:int = -1
    colName: str = None

    rowValues: list = None

op = Operation()
parser.parse_args(namespace=op)

print(f'args => {op}')
p = Path(op.filename)

if not p.is_file():
    print ("Not a valid filepath")


def isValidRegex(regexStr: str):
    try:
        re.compile(regexStr)
        return True
    except re.error as e:
        print(e)
        return False

class ValidationError(ValueError):
    pass
#perform the operation
#validate all required params available for particular op

class OpDelegator:
    """docstring for OpDelegator."""
    def __init__(self):
        self.opHandlerMap = {}
        self.opValidatorMap = {}


    def register(self,name: str, handler,validator = None):
        if name is None or type(name) != str:
            raise ValueError("Name cannot be none and must be of type string")
        
        if handler is None or not callable(handler):
            raise ValueError("Handler cannot be None and must be of a function")

        if not validator is None and callable(validator):
            raise ValueError("Validator is not a function")


        self.opHandlerMap[name] = handler
        self.opValidatorMap[name] = validator if not validator is None else self.__no_validator

    def handle(self,op: Operation):
        if not op.func in self.opHandlerMap:
            raise LookupError(f"No handler for function: {op.func}")

        kwargs = vars(op)
        self.opValidatorMap(op.func)(**kwargs)
        self.opHandlerMap[op.func](op)

    def __no_validator(*args,**kwargs):
        pass 
    

def mapArgValidator(regexIn: str,regexOut: str):
    #map needs a regin and a regout with a ci or cname not both
    #cname takes precedent over ci if both present
    if op.regexIn is None or not isValidRegex(regexIn):
        raise ValidationError(f"Invalid regexIn: {regexIn}")
        
    if op.regexOut is None or not isValidRegex(regexOut):
        raise ValidationError(f"Invalid regexOut: {regexOut}")
    
    #map 
    #valid filename
    #valid regixin
    #valid regixout
    #check valid ci or cname
    #cname takes priority if both present
    if op.colIndex == -1 and op.colName is None:
        raise ValueError("No colIndex or colName specified")

    return True

def mapHandler(op):

    #check col outside num cols
    #assume first row is header row
    print(op.regexIn,op.regexOut)
    pattern = re.compile(op.regexIn)
    
    with open(op.filename,'r+') as file:
        firstLine = file.readline()
        vals = firstLine.split(",")
        colIndex = -1#
        if not op.colName is None:
            #check for colName
            #convert to a column index
            for i,v in enumerate(vals):
                # print(v.lower(),op.colName.lower())
                if v.lower() == '"'+op.colName.lower() + '"':
                    colIndex = i
                    break
        if colIndex == -1 and op.colIndex == -1:
            raise ValueError("No column name or valid column index provided")
        #no colName provided use colIndex provided
        if op.colIndex != -1 and colIndex == -1:
            colIndex = op.colIndex

        print(f"colIndex: {colIndex}")
        outputRows =[firstLine]
        #colName >> colIndex  iff both provided
        line = file.readline()
        while line != "":
            row = line.split(",")
            #check row has enough columns for index
            if colIndex < len(row):
                #match 
                #remove the quotes
                if pattern.fullmatch(row[colIndex][1:-1]):
                    row[colIndex] = "\""+op.regexOut + "\""
                    # print(row)
            outputRows.append(",".join(row))
            # print(line)
            line = file.readline()
        #rewrite name of open file 
        file.truncate(0)
        file.seek(0)   
        # with open(f'{op.filename[0:-4]}_edit.csv',"w",encoding="utf-8") as outFile:
            # outFile.writelines(outputRows)
        file.writelines(outputRows)
    #if cname arg exists if cname not in header row raise error 
    #no col with name 

delegator = OpDelegator()
delegator.register("map",mapHandler,mapArgValidator)

delegator.handle(op)
match op.func:
    # case "simplify":
    #     """
    #         remove excess spaces in column values 
    #         only single spaced values
    #     """
    #     """
    #         if prefix is there then out must also be there 
    #     """

    #     if not hasValidArgs(op.func):
    #         raise ValidationError("Invalid arguments passed")
    case "pop":
        pass
    case "prepend":
        #what does this do 
        #prepend a row to the entire file 
        if op.rowValues is None:
            raise ValueError("--rowVals cannot be None")


        with open(op.filename,'r+') as f:
            lines = [",".join(['"' + str(x) +'"' for x in op.rowValues]) + "\n"]
            lines += f.readlines()

            f.truncate(0)
            f.seek(0)

            f.writelines(lines)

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